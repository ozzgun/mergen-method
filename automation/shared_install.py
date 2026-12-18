#!/usr/bin/env python3
"""Owned shared installation. No agent execution, downloads or implicit copy fallback."""
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path
import shutil
import stat
import sys
import uuid

import adapters
import skill_lint
import skill_provenance
from task_state import load

ROOT = Path(__file__).resolve().parents[1]
BEGIN = b'\n\n<!-- mergen:begin -->\n'
END = b'<!-- mergen:end -->\n'
HELPERS = ('docs_lint.py', 'security_scan.py', 'framework_inventory.py', 'context_map.py', 'context_recovery.py')
GENERATOR = 1
# Frozen release inventory. Never infer old ownership from a directory listing.
LEGACY_VERSIONS = ('1.0.0', '1.0.1')
LEGACY_SKILLS = frozenset((
    'adr-writing', 'change-planning', 'code-review', 'database-migration',
    'dependency-security', 'documentation-management', 'framework-best-practices',
    'knowledge-capture', 'secure-coding', 'security-review', 'systematic-debugging', 'test-design',
))
SKILL_NOTE = b'In the contract, `change-planning` means `mergen-change-planning`.\n'
RESOURCE_NAMES = ('helpers', 'templates', 'WORKING_CONTRACT.md', '.gitignore')
MARKERS = (b'<!-- mergen:', b'<!-- dev-agent-toolkit:')


def resources(root):
    # Both scopes ship exactly the same assets. Only entry points differ.
    return {
        'helpers': {name: (root / 'automation' / name).read_bytes() for name in HELPERS},
        'templates': files(root / 'templates'),
        'WORKING_CONTRACT.md': (root / 'instructions/WORKING_CONTRACT.md').read_bytes(),
        '.gitignore': b'.install/\n',
    }


def metadata(home):
    return base(home) / '.install'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True) + '\n').encode()


def link_text(value):
    # Windows readlink may return the extended-length prefix for a normal path.
    return os.path.normcase(os.path.normpath(str(value).removeprefix('\\\\?\\')))


def base(home):
    return Path(home) / '.agents/mergen'


def state_path(home):
    return base(home) / 'manifest.json'


def redirected(path):
    return path.is_symlink() or (path.exists() and bool(
        getattr(path.lstat(), 'st_file_attributes', 0) & 0x400))


def safe_parents(path):
    for parent in path.parents:
        if redirected(parent):
            raise ValueError(f'redirected parent: {parent}')


def files(path):
    safe_parents(path)
    if redirected(path):
        raise ValueError(f'redirected resource: {path}')
    result = {}
    def walk(folder):
        for item in sorted(folder.iterdir()):
            if redirected(item):
                raise ValueError(f'redirected resource: {item}')
            if item.is_dir():
                walk(item)
            elif item.is_file():
                result[item.relative_to(path).as_posix()] = item.read_bytes()
            else:
                raise ValueError(f'unsupported resource: {item}')
    walk(path)
    return result


def lf(data):
    return data.replace(b'\r\n', b'\n')


def fingerprint(path, *, portable=False):
    # Only project text comparisons opt in. Rollback and concurrent-change
    # detection must always compare the exact bytes that were previewed.
    def checksum(data):
        return digest(lf(data) if portable else data)

    safe_parents(path)
    if path.is_symlink():
        return {'kind': 'link', 'target': link_text(os.readlink(path))}
    if redirected(path):
        raise ValueError(f'redirected artifact: {path}')
    if not path.exists():
        return None
    if path.is_file():
        return {'kind': 'file', 'sha256': checksum(path.read_bytes())}
    if path.is_dir():
        return {'kind': 'tree', 'files': {k: checksum(v) for k, v in files(path).items()}}
    raise ValueError(f'unsupported artifact: {path}')


def block(data):
    # Reject partial/duplicated markers, including a damaged separator.
    if data.count(b'<!-- mergen:begin -->') != 1 or data.count(b'<!-- mergen:end -->') != 1:
        raise ValueError('missing or duplicate managed marker')
    # Match the entire separator so a personal trailing CR stays outside
    # an appended LF block. A Git checkout can convert the block to CRLF.
    for newline in (b'\n', b'\r\n'):
        begin = BEGIN.replace(b'\n', newline)
        end = END.replace(b'\n', newline)
        start = data.find(begin)
        stop = data.find(end)
        if 0 <= start < stop:
            return data[start:stop + len(end)]
    raise ValueError('malformed managed marker')


def skill_names(version=None):
    if version in LEGACY_VERSIONS:
        return LEGACY_SKILLS
    catalog = load(ROOT / 'integrations/skill-hashes.json')['files']
    return {Path(name).parent.name for name in catalog if name.endswith('/SKILL.md')}


def verify_catalog(home, state, instructions, skill_roots, *, project=False):
    """Derive required ownership independently of the manifest's entry list."""
    expected = {base(home) / name: 'resource' for name in RESOURCE_NAMES}
    expected.update({path: 'generated' for path in instructions})
    canonical = home / '.agents/skills'
    names = skill_names(state.get('version'))
    for folder in set(skill_roots) | {canonical}:
        if folder == canonical:
            method = 'skill' if project else 'canonical'
        elif project:
            method = 'copy' if state['copy_skills'] else 'link'
        else:
            method = 'copy' if state['copy_links'] else 'symlink'
        for name in names:
            expected[folder / name] = method
    actual = {(home / row['path'] if project else Path(row['path'])): row['method']
              for row in state['entries']}
    # The entry digest also covers nested file inventories and ownership flags.
    # It detects accidental changes, not a forged manifest.
    recorded = state['source_sha256'] if project else state['entries_sha256']
    if (actual != expected or len(actual) != len(state['entries'])
            or digest(encoded(state['entries'])) != recorded):
        raise ValueError('incomplete or inconsistent ownership catalog; check the manifest and release version')


def read_state(home):
    path = state_path(home)
    safe_parents(path)
    if redirected(path):
        raise ValueError('redirected ownership manifest')
    if not path.exists():
        return None
    state = load(path)
    if (not isinstance(state, dict) or state.get('schema_version') != 1
            or state.get('mode') != 'global' or state.get('home') != str(home)):
        raise ValueError('invalid ownership manifest or different home')
    allowed = [Path(home), *(Path(p) for p in state['config_roots'].values())]
    seen = set()
    for entry in state['entries']:
        target = Path(entry['path'])
        if (not target.is_absolute() or '..' in target.parts or entry['path'] in seen
                or not any(target != root and target.is_relative_to(root) for root in allowed)):
            raise ValueError('invalid owned target')
        seen.add(entry['path'])
    locations = state['locations']
    if (not locations or sorted(row['adapter_id'] for row in locations) != state['adapters']
            or sorted(state['config_roots']) != state['adapters']):
        raise ValueError('inconsistent global adapter catalog')
    verify_catalog(Path(home), state, [Path(row['instructions']) for row in locations],
                   [Path(row['skills']) for row in locations])
    return state


def check_owned(entry, *, portable=False):
    path = Path(entry['path'])
    current = fingerprint(path, portable=portable)
    if entry['method'] == 'generated':
        if not current or current['kind'] != 'file':
            raise ValueError(f'instruction drift: {path}')
        try:
            managed = block(path.read_bytes())
            matches = digest(lf(managed) if portable else managed) == entry['block_sha256']
        except ValueError:
            matches = False
    else:
        matches = current == entry['fingerprint']
    if not matches:
        raise ValueError(f'owned content drift: {path}')


def retire_skills(home, old, entries, changes):
    # read_state verified the complete catalog and check_owned verified its bytes.
    # Only retire an exact sibling of its replacement in the same transaction.
    if not old:
        return
    current = {Path(e['path']) for e in entries}
    for entry in old['entries']:
        key = Path(entry['path'])
        if key in current:
            continue
        replacement = key.with_name('mergen-' + key.name)
        if (old['version'] not in LEGACY_VERSIONS or key.name not in LEGACY_SKILLS
                or entry['method'] not in ('canonical', 'skill', 'copy', 'symlink', 'link')
                or replacement not in current):
            raise ValueError('owned paths changed; remove the managed installation first')
        # Project paths are relative. Global paths are absolute.
        path = home / key
        before = fingerprint(path)
        # A file might change while we prepare its replacement. Bind the
        # transaction's exact before-image to a fresh ownership check.
        check_owned({**entry, 'path': str(path)}, portable=old['mode'] == 'project-snapshot')
        changes.append({'path': str(path), 'before': before, 'after': None, 'payload': None})


def plan(root, home, documents, config_roots=None, copy_links=None, remove=False, remove_targets=None):
    root, home = Path(root), Path(os.path.abspath(home))
    if (metadata(home) / 'transaction').exists():
        raise ValueError('unfinished transaction; run --recover first')
    old = read_state(home)
    if remove and old and remove_targets is not None and sorted(set(remove_targets)) != old['adapters']:
        raise ValueError('partial removal is unsupported; installed targets: ' + ', '.join(old['adapters']))
    if not old and not remove and (home / '.agents/dev-agent-toolkit/state.json').exists():
        raise ValueError('existing managed installation detected; use a separate home or migrate explicitly')
    old_entries = {e['path']: e for e in old['entries']} if old else {}
    for entry in old_entries.values():
        check_owned(entry)
    changes, entries = [], []

    def add(path, payload, method, created_file=False):
        path = Path(path)
        before = fingerprint(path)
        if method == 'generated':
            if before and before['kind'] != 'file':
                raise ValueError(f'instruction is not a regular file: {path}')
            data = path.read_bytes() if before else b''
            previous = old_entries.get(str(path))
            if previous:
                rendered = data.replace(block(data), payload, 1)
                created_file = previous['created_file']
            else:
                if any(marker in data for marker in MARKERS):
                    raise ValueError(f'unowned managed marker: {path}')
                rendered = data + payload
                created_file = before is None
            entry = {'path': str(path), 'method': method, 'block_sha256': digest(payload),
                     'created_file': created_file}
            payload = rendered
        else:
            if before is not None and str(path) not in old_entries:
                raise ValueError(f'unowned collision: {path}')
            entry = {'path': str(path), 'method': method}
        if isinstance(payload, dict):
            after = {'kind': 'tree', 'files': {k: digest(v) for k, v in payload.items()}}
        elif isinstance(payload, Path):
            after = {'kind': 'link', 'target': link_text(payload)}
        elif payload is None:
            after = None
        else:
            after = {'kind': 'file', 'sha256': digest(payload)}
        if method != 'generated':
            entry['fingerprint'] = after
        if any(e['path'] == str(path) for e in entries):
            if entry != next(e for e in entries if e['path'] == str(path)):
                raise ValueError(f'incompatible delivery targets: {path}')
            return
        entries.append(entry)
        if before != after:
            changes.append({'path': str(path), 'before': before, 'after': after, 'payload': payload})

    if remove:
        for entry in old_entries.values():
            path = Path(entry['path'])
            before = fingerprint(path)
            payload = None
            if entry['method'] == 'generated':
                payload = path.read_bytes().replace(block(path.read_bytes()), b'', 1)
                if not payload and entry['created_file']:
                    payload = None
            after = None if payload is None else {'kind': 'file', 'sha256': digest(payload)}
            changes.append({'path': str(path), 'before': before, 'after': after, 'payload': payload})
        state = None
    else:
        errors, _, count = skill_lint.validate(root)
        if errors or not count:
            raise ValueError('invalid skill sources: ' + '; '.join(errors))
        trusted = json.loads((root / 'integrations/skill-hashes.json').read_text())
        if trusted.get('files') != skill_provenance.hashes(root):
            raise ValueError('skill integrity manifest mismatch')
        config_roots = dict(config_roots or {})
        ids = [doc['adapter_id'] for doc in documents]
        if not ids or len(set(ids)) != len(ids) or set(config_roots) - set(ids):
            raise ValueError('empty/duplicate adapters or unknown config root')
        if old:
            if sorted(ids) != old['adapters']:
                raise ValueError('adapter selection changed; remove the managed installation before changing targets')
            config_roots = {**old['config_roots'], **config_roots}
        copy_links = old['copy_links'] if old and copy_links is None else bool(copy_links)
        canonical = home / '.agents/skills'
        helper_path = base(home) / 'helpers'
        assets = resources(root)
        policy = assets['WORKING_CONTRACT.md']
        generated = (BEGIN + f'<!-- generator: {GENERATOR}; policy-sha256: {digest(policy)} -->\n'.encode()
                     + policy.rstrip() + b'\n\n## Mergen Method resources\n\n' + SKILL_NOTE
                     + f'Helper references (`automation/<name>` or bare helper filenames) resolve under `{helper_path}`. Invoke with the Python 3 interpreter for this environment and an explicit project path; do not change the project working directory to the toolkit.\n'.encode()
                     + f'Optional templates: `{base(home) / "templates"}`. Project-local resources take precedence when the project has its own Mergen installation.\n'.encode()
                     + ('Available helpers: ' + ', '.join(f'`{name}`' for name in HELPERS) + '.\n').encode() + END)
        for name, content in assets.items():
            add(base(home) / name, content, 'resource')
        sources = {folder.name: files(folder) for folder in sorted((root / 'skills').iterdir()) if folder.is_dir()}
        for name, contents in sources.items():
            add(canonical / name, contents, 'canonical')
        resolved, locations = {}, []
        for doc in documents:
            errors = adapters.validate(doc)
            if errors:
                raise ValueError('; '.join(errors))
            identity = doc['adapter_id']
            config = Path(config_roots.get(identity, home / doc['config']['default_dir']))
            if not config.is_absolute() or '..' in config.parts:
                raise ValueError('config roots must be absolute normalized paths')
            resolved[identity] = str(config)
            preview = adapters.preview(doc, home, home, config)['locations']
            delivery = doc['delivery']
            if delivery['instructions'] != 'generated' or delivery['skills'] == 'unavailable':
                raise ValueError(f'unsupported delivery: {identity}')
            instruction = Path(preview[delivery['instruction_target']])
            skills = Path(preview[delivery['skill_target']])
            for location in doc['locations']:
                path = Path(preview[location['id']])
                if location['scope'] != 'user':
                    continue
                if location['kind'] == 'instructions' and location['id'].endswith('override') and path.exists():
                    raise ValueError(f'instruction override needs review: {path}')
                if location['kind'] == 'skills' and path not in (skills, canonical):
                    for name in sources:
                        if (path / name).exists() or (path / name).is_symlink():
                            raise ValueError(f'alternative skill collision: {path / name}')
            add(instruction, generated, 'generated')
            if skills != canonical:
                if not copy_links and delivery['skills'] != 'symlink':
                    raise ValueError(f'{identity}: separate skill root needs explicit --copy-skills')
                for name, contents in sources.items():
                    add(skills / name, contents if copy_links else canonical / name, 'copy' if copy_links else 'symlink')
            candidates = [{'path': preview[loc['id']], 'kind': loc['kind'], 'id': loc['id']}
                          for loc in doc['locations'] if loc['scope'] == 'user']
            locations.append({'adapter_id': identity, 'instructions': str(instruction), 'skills': str(skills),
                              'candidates': candidates,
                              'verification': doc['verification'], 'runtime': doc['runtime']})
        retire_skills(home, old, entries, changes)
        # Prevent a custom adapter from nesting one owned artifact inside another.
        paths = [Path(e['path']) for e in entries] + [state_path(home)]
        paths.extend(Path(c['path']) for c in changes if c['after'] is None)
        if len(set(paths)) != len(paths):
            raise ValueError('overlapping owned targets')
        if any(Path(e['path']).is_relative_to(base(home)) and e['method'] != 'resource' for e in entries):
            raise ValueError('adapter target overlaps installer metadata')
        for i, path in enumerate(paths):
            if any(path != other and (path.is_relative_to(other) or other.is_relative_to(path)) for other in paths[i + 1:]):
                raise ValueError('overlapping owned targets')
        state = {'schema_version': 1, 'generator_version': GENERATOR, 'home': str(home),
                 'mode': 'global', 'version': (root / 'VERSION').read_text().strip(),
                 'adapters': sorted(ids), 'config_roots': resolved, 'copy_links': copy_links,
                 'policy_sha256': digest(policy), 'locations': locations, 'entries': entries,
                 'entries_sha256': digest(encoded(entries)),
                 'source_sha256': digest(encoded({'skills': trusted['files'], 'policy': digest(policy),
                     'resources': [e['fingerprint'] for e in entries if e['method'] == 'resource'], 'adapters': documents}))}
    payload = encoded(state) if state else None
    after = {'kind': 'file', 'sha256': digest(payload)} if payload else None
    before = fingerprint(state_path(home))
    if before != after:
        changes.append({'path': str(state_path(home)), 'before': before, 'after': after, 'payload': payload})
    retained = state or old or {'config_roots': {}}
    return {'home': str(home), 'changes': changes, 'state': state, 'native_loading': 'not-run',
            'allowed_roots': [str(home), *retained['config_roots'].values()]}


def replace(source, target):
    os.replace(source, target)


def discard(path):
    safe_parents(path)
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.exists():
        if redirected(path):
            raise ValueError(f'refusing redirected deletion: {path}')
        shutil.rmtree(path)


def finish(transaction):
    backups = transaction.parent / 'backups'
    safe_parents(backups / 'entry')
    backups.mkdir(exist_ok=True)
    transaction.rename(backups / uuid.uuid4().hex)


def recover(home, *, scope='global'):
    home = Path(os.path.abspath(home))
    transaction = metadata(home) / 'transaction'
    safe_parents(transaction / 'journal.json')
    safe_parents(transaction.parent / 'backups/entry')
    safe_parents(transaction / 'old/entry')
    if redirected(transaction / 'journal.json'):
        raise ValueError('redirected recovery journal')
    journal = load(transaction / 'journal.json')
    if journal.get('scope') != scope:
        raise ValueError('use the same installation scope for recovery')
    roots = [Path(path) for path in journal['allowed_roots']]
    if journal['home'] != str(home) or any(not path.is_absolute() or '..' in path.parts for path in roots):
        raise ValueError('invalid recovery roots')
    seen = set()
    for i, row in enumerate(journal['changes']):
        target = Path(row['path'])
        if (row['slot'] != str(i) or target in seen or not target.is_absolute() or '..' in target.parts
                or not any(target != root and target.is_relative_to(root) for root in roots)):
            raise ValueError('invalid recovery target')
        seen.add(target)
    if journal['committed']:
        finish(transaction)
        return
    # Preflight every path before restoring any of them. Post-crash edits are conflicts.
    for row in journal['changes']:
        current = fingerprint(Path(row['path']))
        backup = transaction / 'old' / row['slot']
        if current not in (row['before'], row['after']) and not (current is None and fingerprint(backup) == row['before']):
            raise ValueError(f'recovery conflict; preserve and reconcile: {row["path"]}')
        if current != row['before'] and row['before'] is not None and fingerprint(backup) != row['before']:
            raise ValueError(f'missing or modified recovery backup: {row["path"]}')
    for row in reversed(journal['changes']):
        target = Path(row['path'])
        backup = transaction / 'old' / row['slot']
        if fingerprint(target) == row['before']:
            continue
        if fingerprint(backup) == row['before'] and row['before'] is not None:
            discard(target)
            replace(backup, target)
        elif row['before'] is None:
            discard(target)
        else:
            raise ValueError(f'missing recovery backup: {target}')
    finish(transaction)


def windows_access(target, previous):
    """Replace the private staging DACL with the destination's access policy."""
    import ctypes
    from ctypes import wintypes as w

    api = ctypes.WinDLL('advapi32', use_last_error=True)
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    file_object, dacl_info = 1, 4  # SE_FILE_OBJECT, DACL_SECURITY_INFORMATION
    protected, inherit = 0x80000000, 0x20000000
    descriptor, acl = w.LPVOID(), w.LPVOID()
    flags = dacl_info | inherit
    try:
        if previous is not None:
            # Keep explicit access rules, including private personal instructions.
            error = api.GetNamedSecurityInfoW(str(previous), file_object, dacl_info,
                                              None, None, ctypes.byref(acl), None,
                                              ctypes.byref(descriptor))
            if error:
                raise ctypes.WinError(error)
            control, revision = w.WORD(), w.DWORD()
            if not api.GetSecurityDescriptorControl(descriptor, ctypes.byref(control),
                                                     ctypes.byref(revision)):
                raise ctypes.WinError(ctypes.get_last_error())
            if control.value & 0x1000:  # SE_DACL_PROTECTED
                flags = dacl_info | protected
        else:
            # An empty ACL has no explicit grants. Windows adds inheritable
            # rules from the actual parent. A NULL ACL would grant full access.
            empty = ctypes.create_string_buffer(8)
            if not api.InitializeAcl(empty, len(empty), 2):
                raise ctypes.WinError(ctypes.get_last_error())
            acl = ctypes.cast(empty, w.LPVOID)
        if not acl:
            raise ValueError(f'cannot safely reproduce missing access rules: {target}')
        error = api.SetNamedSecurityInfoW(str(target), file_object, w.DWORD(flags),
                                          None, None, acl, None)
        if error:
            raise ctypes.WinError(error)
    finally:
        if descriptor:
            kernel.LocalFree(descriptor)


def apply(plan, *, scope='global'):
    if not plan['changes']:
        return
    home = Path(plan['home'])
    transaction = metadata(home) / 'transaction'
    safe_parents(transaction / 'journal.json')
    safe_parents(transaction.parent / 'backups/entry')
    for row in plan['changes']:
        if fingerprint(Path(row['path'])) != row['before']:
            raise ValueError(f'target changed after preview: {row["path"]}')
    def device(path):
        while not path.exists():
            path = path.parent
        return path.stat().st_dev
    if any(device(Path(row['path']).parent) != device(transaction.parent) for row in plan['changes']):
        raise ValueError('transaction targets must share a filesystem with the managed home')
    # Ignore retained backups even after removing all managed resources.
    ignore = transaction.parent / '.gitignore'
    current = fingerprint(ignore)
    if current not in (None, {'kind': 'file', 'sha256': digest(b'*\n')}):
        raise ValueError('installer metadata ignore file changed')
    transaction.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if current is None:
        with ignore.open('xb') as output:
            output.write(b'*\n')
    journal = {'scope': scope, 'home': str(home), 'allowed_roots': plan['allowed_roots'], 'committed': False, 'changes': [
        {**{k: row[k] for k in ('path', 'before', 'after')}, 'slot': str(i)}
        for i, row in enumerate(plan['changes'])]}
    # Publish the lock and complete journal together. A crash before rename
    # leaves no active transaction and has touched no installation targets.
    pending_dir = Path(tempfile.mkdtemp(prefix='preparing-', dir=transaction.parent))
    try:
        (pending_dir / 'journal.json').write_bytes(encoded(journal))
        if transaction.exists() or redirected(transaction):
            raise ValueError('unfinished transaction; run --recover first')
        pending_dir.rename(transaction)
    except BaseException:
        shutil.rmtree(pending_dir, ignore_errors=True)
        raise
    try:
        (transaction / 'old').mkdir()
        (transaction / 'new').mkdir()
        for i, row in enumerate(plan['changes']):
            staged = transaction / 'new' / str(i)
            payload = row['payload']
            if isinstance(payload, dict):
                staged.mkdir()
                for relative, data in payload.items():
                    dest = staged / relative
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(data)
            elif isinstance(payload, Path):
                staged.symlink_to(payload, target_is_directory=True)
            elif payload is not None:
                staged.write_bytes(payload)
                target = Path(row['path'])
                if target.is_file() and not target.is_symlink():
                    staged.chmod(stat.S_IMODE(target.stat().st_mode))
                else:
                    staged.chmod(0o600)
            if fingerprint(staged) != row['after']:
                raise ValueError('staged content mismatch')
        for i, row in enumerate(plan['changes']):
            target = Path(row['path'])
            if fingerprint(target) != row['before']:
                raise ValueError(f'target changed during installation: {target}')
            target.parent.mkdir(parents=True, exist_ok=True)
            if row['before'] is not None:
                replace(target, transaction / 'old' / str(i))
            if row['after'] is not None:
                replace(transaction / 'new' / str(i), target)
                if os.name == 'nt' and row['after']['kind'] != 'link' and target != state_path(home):
                    backup = transaction / 'old' / str(i)
                    previous = backup if row['before'] and row['before']['kind'] == row['after']['kind'] else None
                    windows_access(target, previous)
        journal['committed'] = True
        pending = transaction / 'journal.next'
        pending.write_bytes(encoded(journal))
        os.replace(pending, transaction / 'journal.json')
    except Exception:
        recover(home, scope=scope)
        raise
    finish(transaction)


def doctor(home):
    home = Path(os.path.abspath(home))
    try:
        state = read_state(home)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return {'integrity': 'conflict', 'issues': [str(exc)], 'native_loading': 'not-run'}
    issues = []
    if (metadata(home) / 'transaction').exists():
        issues.append('unfinished transaction; run --recover')
    if not state:
        return {'integrity': 'conflict' if issues else 'not-installed', 'issues': issues, 'native_loading': 'not-run'}
    for entry in state['entries']:
        try:
            check_owned(entry)
        except (OSError, ValueError) as exc:
            issues.append(str(exc))
    locations = []
    for row in state['locations']:
        executable = row['runtime']['executable']
        locations.append({**row, 'executable_path': shutil.which(executable) if executable else None,
                          'installed_version': 'not-probed'})
        for candidate in row['candidates']:
            path = Path(candidate['path'])
            if candidate['kind'] == 'instructions' and candidate['id'].endswith('override') and path.exists():
                issues.append(f'instruction override needs review: {path}')
            if candidate['kind'] == 'skills' and str(path) != row['skills']:
                for entry in state['entries']:
                    if entry['method'] == 'canonical' and (path / Path(entry['path']).name).exists():
                        issues.append(f'alternative skill collision: {path / Path(entry["path"]).name}')
    return {'integrity': 'conflict' if issues else 'ok', 'issues': issues, 'locations': locations,
            'version': state['version'], 'source_sha256': state['source_sha256'], 'native_loading': 'not-run',
            'discovery_limits': 'Filesystem integrity only. Native settings, disabled skills, plugins, project overrides and instruction limits require session inspection.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--home', type=Path, help='explicit home; ignores native config environment overrides when supplied')
    parser.add_argument('--targets', nargs='+', help='default: codex; with --adapter: only supplied manifests')
    parser.add_argument('--adapter', action='append', type=Path, default=[], help='additional local manifest')
    parser.add_argument('--config-root', action='append', default=[], metavar='ADAPTER=PATH')
    parser.add_argument('--copy-skills', action='store_true', default=None)
    parser.add_argument('--dry-run', action='store_true')
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument('--doctor', action='store_true')
    actions.add_argument('--remove', action='store_true')
    actions.add_argument('--recover', action='store_true')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    if args.dry_run and (args.doctor or args.recover):
        parser.error('--dry-run applies to installation or removal')
    home = Path(os.path.abspath(args.home or Path.home()))
    try:
        if args.doctor:
            result = doctor(home)
        elif args.recover:
            recover(home)
            result = {'status': 'recovered', 'native_loading': 'not-run'}
        else:
            if args.remove and (args.adapter or args.config_root or args.copy_skills):
                raise ValueError('removal uses saved locations; omit --adapter, --config-root and --copy-skills')
            names = args.targets
            if names is None:
                previous = None if args.adapter or args.remove else read_state(home)
                names = [] if args.adapter else previous['adapters'] if previous else ['codex']
            names = ['claude', 'codex', 'copilot'] if 'all' in names else names
            if any('/' in name or '\\' in name or name in ('.', '..') for name in names):
                raise ValueError('invalid adapter name')
            documents = [] if args.remove else [load(path) for path in
                         [*(ROOT / 'adapters' / (name + '.json') for name in names), *args.adapter]]
            config = {}
            if args.home is None:
                for doc in documents:
                    env = doc['config']['home_env']
                    if env and os.environ.get(env):
                        config[doc['adapter_id']] = os.environ[env]
            supplied = set()
            for value in args.config_root:
                key, separator, path = value.partition('=')
                if not separator or key in supplied:
                    raise ValueError('expected unique ADAPTER=PATH config root')
                supplied.add(key)
                config[key] = path
            prepared = plan(ROOT, home, documents, config, args.copy_skills, args.remove,
                            remove_targets=names if args.targets else None)
            result = {'status': 'preview' if args.dry_run else 'removed' if args.remove else 'installed',
                      'changes': [{k: v for k, v in row.items() if k != 'payload'} for row in prepared['changes']],
                      'native_loading': 'not-run'}
            if not args.dry_run:
                apply(prepared)
        print(json.dumps(result, indent=2) if args.json else
              '\n'.join([f'{k}: {v}' for k, v in result.items() if k not in ('changes', 'locations')]
                        + [f'{row["path"]}: {"remove" if row["after"] is None else "write"}' for row in result.get('changes', [])]
                        + [f'{row["adapter_id"]}: skills={row["skills"]}; instructions={row["instructions"]}; executable={row["executable_path"]}' for row in result.get('locations', [])]))
        return 1 if result.get('integrity') in ('conflict', 'not-installed') else 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({'status': 'error', 'reason': str(exc)}) if args.json else f'ERROR: {exc}')
        return 1


if __name__ == '__main__':
    raise SystemExit('Use install.py --global to select a user installation explicitly.')
