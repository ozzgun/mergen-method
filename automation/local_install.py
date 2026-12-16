#!/usr/bin/env python3
"""Project-owned snapshots. Reuses shared transaction/recovery mechanics; no home writes."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import sys

import adapters
import shared_install as shared
import skill_lint
import skill_provenance
from task_state import load

ROOT = Path(__file__).resolve().parents[1]
INSTRUCTIONS = {'AGENTS.md', 'CLAUDE.md', '.github/copilot-instructions.md'}
RESOURCES = {'.agents/mergen/' + name for name in shared.RESOURCE_NAMES}


def project_root(path):
    path = Path(os.path.abspath(path))
    shared.safe_parents(path / 'AGENTS.md')
    if not path.is_dir() or shared.redirected(path):
        raise ValueError('project must be an existing, non-redirected directory')
    return path


def target(project, relative):
    part = PurePosixPath(relative)
    if (not relative or '\\' in relative or ':' in relative or part.is_absolute()
            or '..' in part.parts or part.as_posix() != relative):
        raise ValueError('invalid project-relative target')
    allowed_skill = (len(part.parts) == 3 and part.parts[0] in ('.agents', '.claude')
                     and part.parts[1] == 'skills' and part.name not in ('.', '..'))
    if relative not in INSTRUCTIONS | RESOURCES and not allowed_skill:
        raise ValueError('unexpected managed target: ' + relative)
    return project / part


def state_path(project):
    return shared.state_path(project)


def transaction_base(project):
    return shared.metadata(project)


def layout(root, selected):
    """Separate managed destinations from additional host discovery roots."""
    instructions = {'AGENTS.md'}
    managed = {'.agents/skills'}
    discovered = set()
    for name in selected:
        doc = load(root / 'adapters' / (name + '.json'))
        errors = adapters.validate(doc)
        if errors:
            raise ValueError('; '.join(errors))
        locations = {loc['id']: loc['path'] for loc in doc['locations'] if loc['scope'] == 'project'}
        instructions.add(locations['project-instructions'])
        managed.add(locations.get('project-agent-skills', locations['project-skills']))
        discovered.update(loc['path'] for loc in doc['locations']
                          if loc['scope'] == 'project' and loc['kind'] == 'skills')
    return instructions, managed, discovered - managed


def read_state(project):
    path = state_path(project)
    current = shared.fingerprint(path)
    if current is None:
        return None
    if current['kind'] != 'file':
        raise ValueError('manifest is not a regular file')
    state = load(path)
    if not isinstance(state, dict) or state.get('schema_version') != 1 or state.get('mode') != 'project-snapshot':
        raise ValueError('unowned or unsupported project manifest; preserve and migrate explicitly')
    seen = set()
    for entry in state['entries']:
        path = target(project, entry['path'])
        if path in seen or (entry['method'] == 'generated') != (entry['path'] in INSTRUCTIONS):
            raise ValueError('invalid or duplicate owned entry')
        seen.add(path)
    selected = state['adapters']
    if not selected or set(selected) - {'codex', 'claude', 'copilot'} or sorted(set(selected)) != selected:
        raise ValueError('invalid project adapter catalog')
    instructions, roots, _ = layout(ROOT, selected)
    shared.verify_catalog(project, state, [project / path for path in instructions],
                          [project / path for path in roots], project=True)
    return state


def check_owned(project, entry):
    shared.check_owned({**entry, 'path': str(target(project, entry['path']))}, portable=True)


def check_overrides(project, selected, alternatives):
    if 'codex' in selected and (project / 'AGENTS.override.md').exists():
        raise ValueError('AGENTS.override.md takes precedence; reconcile before installation')
    for folder in sorted(alternatives):
        for name in sorted(shared.skill_names()):
            path = project / folder / name
            shared.safe_parents(path)
            if path.exists() or path.is_symlink():
                raise ValueError(f'alternative skill collision: {path}')


def plan(root, project, selected=None, copy_skills=None, remove=False):
    root, project = Path(root), project_root(project)
    if (transaction_base(project) / 'transaction').exists():
        raise ValueError('unfinished transaction; run --recover first')
    old = read_state(project)
    if not old and not remove and (project / '.toolkit/manifest.json').exists():
        raise ValueError('existing managed installation detected; use a separate project or migrate explicitly')
    selected = sorted(set(selected if selected is not None else (old['adapters'] if old else ['codex'])))
    if not selected or set(selected) - {'claude', 'codex', 'copilot'}:
        raise ValueError('choose codex, claude or copilot')
    if old and selected != old['adapters']:
        raise ValueError('adapter selection changed; remove managed installation first')
    copy_skills = old['copy_skills'] if old and copy_skills is None else bool(copy_skills)
    previous = {e['path']: e for e in old['entries']} if old else {}
    for entry in previous.values():
        check_owned(project, entry)
    changes, entries = [], []

    def add(relative, payload, method):
        path = target(project, relative)
        before = shared.fingerprint(path)
        entry = {'path': relative, 'method': method}
        if method == 'generated':
            if before and before['kind'] != 'file':
                raise ValueError('instruction must be a regular file: ' + relative)
            original = path.read_bytes() if before else b''
            entry.update(block_sha256=shared.digest(payload),
                         created_file=previous[relative]['created_file'] if relative in previous else before is None)
            if relative in previous:
                existing = shared.block(original)
                if shared.lf(existing) == payload:
                    payload = original
                else:
                    if existing.startswith(b'\r\n'):
                        payload = payload.replace(b'\n', b'\r\n')
                    payload = original.replace(existing, payload, 1)
            else:
                if any(marker in original for marker in shared.MARKERS):
                    raise ValueError('unowned managed marker: ' + relative)
                payload = original + payload
        elif before is not None and relative not in previous:
            raise ValueError('unowned collision: ' + relative)
        if isinstance(payload, dict):
            after = {'kind': 'tree', 'files': {k: shared.digest(v) for k, v in payload.items()}}
        elif isinstance(payload, Path):
            after = {'kind': 'link', 'target': shared.link_text(payload)}
        else:
            after = {'kind': 'file', 'sha256': shared.digest(payload)}
        if method != 'generated':
            entry['fingerprint'] = after
        entries.append(entry)
        if before != after and (method == 'generated' or shared.fingerprint(path, portable=True) != after):
            changes.append({'path': str(path), 'before': before, 'after': after, 'payload': payload})

    if remove:
        for entry in previous.values():
            path = target(project, entry['path'])
            payload = None
            if entry['method'] == 'generated':
                payload = path.read_bytes().replace(shared.block(path.read_bytes()), b'', 1)
                if not payload and entry['created_file']:
                    payload = None
            changes.append({'path': str(path), 'before': shared.fingerprint(path),
                            'after': {'kind': 'file', 'sha256': shared.digest(payload)} if payload is not None else None,
                            'payload': payload})
        state = None
    else:
        instruction_paths, skill_roots, alternatives = layout(root, selected)
        check_overrides(project, selected, alternatives)
        errors, _, count = skill_lint.validate(root)
        if errors or not count:
            raise ValueError('invalid skill sources: ' + '; '.join(errors))
        trusted = load(root / 'integrations/skill-hashes.json')
        if trusted['files'] != skill_provenance.hashes(root):
            raise ValueError('skill integrity manifest mismatch')
        for name, content in shared.resources(root).items():
            add((shared.base(project) / name).relative_to(project).as_posix(), content, 'resource')
        sources = {p.name: shared.files(p) for p in sorted((root / 'skills').iterdir()) if p.is_dir()}
        for name, data in sources.items():
            add('.agents/skills/' + name, data, 'skill')
        for skill_root in sorted(skill_roots - {'.agents/skills'}):
            for skill, data in sources.items():
                relative = skill_root + '/' + skill
                link = Path(os.path.relpath(project / '.agents/skills' / skill, (project / relative).parent))
                add(relative, data if copy_skills else link, 'copy' if copy_skills else 'link')
        for relative in sorted(instruction_paths):
            prefix = '../' * (len(PurePosixPath(relative).parts) - 1)
            payload = (shared.BEGIN + b'# Mergen Method\n\n'
                + f'Read the [common working contract]({prefix}.agents/mergen/WORKING_CONTRACT.md) for new projects and substantial work. Apply its skill selection rules within the host instruction hierarchy. Preserve project instructions outside this block.\n\n'.encode()
                + b'Project-root paths: skills `.agents/skills/`; helpers `.agents/mergen/helpers/`; optional templates `.agents/mergen/templates/`; ownership/version `.agents/mergen/manifest.json`. References to `automation/<helper>` or bare helper filenames resolve to `.agents/mergen/helpers/<helper>` here. Run helpers with Python 3 and an explicit project path.\n\n'
                + b'For a new project, establish the brief and consequential choices before choosing a stack. For an existing project, inspect current foundations and propose alignment before changing them. Map repository responsibilities and integration order when several repositories form one product. Reuse one existing plan/progress record; instantiate templates only when useful. Installation grants no permission to push, create issues/PRs, merge or deploy.\n' + shared.END)
            add(relative, payload, 'generated')
        if set(previous) - {e['path'] for e in entries}:
            raise ValueError('owned catalog changed; remove managed installation first')
        state = {'schema_version': 1, 'mode': 'project-snapshot', 'adapters': selected,
                 'copy_skills': copy_skills, 'version': (root / 'VERSION').read_text().strip(),
                 'entries': entries, 'source_sha256': shared.digest(shared.encoded(entries))}
    path = state_path(project)
    payload = shared.encoded(state) if state else None
    before = shared.fingerprint(path)
    after = {'kind': 'file', 'sha256': shared.digest(payload)} if payload else None
    if before != after and shared.fingerprint(path, portable=True) != after:
        changes.append({'path': str(path), 'before': before, 'after': after, 'payload': payload})
    return {'home': str(project), 'allowed_roots': [str(project)], 'changes': changes,
            'state': state, 'native_loading': 'not-run'}


def apply(prepared):
    shared.apply(prepared, scope='project')


def recover(project):
    project = project_root(project)
    journal_path = transaction_base(project) / 'transaction/journal.json'
    if (shared.fingerprint(journal_path) or {}).get('kind') != 'file':
        raise ValueError('missing or redirected recovery journal')
    journal = load(journal_path)
    if journal.get('allowed_roots') != [str(project)]:
        raise ValueError('recovery roots do not match this project')
    for row in journal['changes']:
        path = Path(row['path'])
        if not path.is_relative_to(project):
            raise ValueError('recovery target outside project')
        relative = path.relative_to(project).as_posix()
        if path != state_path(project):
            target(project, relative)
    shared.recover(project, scope='project')


def doctor(project):
    project = project_root(project)
    try:
        old = read_state(project)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return {'integrity': 'conflict', 'issues': [str(exc)], 'native_loading': 'not-run'}
    issues = []
    if (transaction_base(project) / 'transaction').exists():
        issues.append('unfinished transaction; run --recover')
    if old:
        for entry in old['entries']:
            try:
                check_owned(project, entry)
            except (OSError, ValueError) as exc:
                issues.append(str(exc))
        try:
            check_overrides(project, old['adapters'], layout(ROOT, old['adapters'])[2])
        except ValueError as exc:
            issues.append(str(exc))
    return {'integrity': 'conflict' if issues else 'ok' if old else 'not-installed', 'issues': issues,
            'version': old['version'] if old else None, 'native_loading': 'not-run',
            'limits': 'Project filesystem integrity only; global skills and host settings can affect native loading.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--targets', nargs='+', choices=['codex', 'claude', 'copilot', 'all'])
    parser.add_argument('--copy-skills', action='store_true', default=None)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--json', action='store_true')
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--doctor', action='store_true')
    action.add_argument('--remove', action='store_true')
    action.add_argument('--recover', action='store_true')
    args = parser.parse_args(argv)
    if args.dry_run and (args.doctor or args.recover):
        parser.error('--dry-run applies to install/update/removal')
    try:
        project = project_root(args.project)
        if args.doctor:
            result = doctor(project)
        elif args.recover:
            recover(project)
            result = {'status': 'recovered'}
        else:
            selected = ['claude', 'codex', 'copilot'] if args.targets and 'all' in args.targets else args.targets
            prepared = plan(ROOT, project, selected, args.copy_skills, args.remove)
            result = {'status': 'preview' if args.dry_run else 'applied', 'project': str(project),
                      'changes': [row['path'] for row in prepared['changes']], 'native_loading': 'not-run'}
            if not args.dry_run:
                apply(prepared)
        print(json.dumps(result, indent=2))
        return 0 if result.get('integrity', 'ok') == 'ok' else 1
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({'status': 'conflict', 'error': str(exc)}))
        return 1


if __name__ == '__main__':
    sys.exit(main())
