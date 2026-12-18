#!/usr/bin/env python3
"""Opt-in, isolated native loading probes; output is evidence for review, never a parity claim."""
import argparse
from collections import Counter
from contextlib import contextmanager
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import queue
import shutil
import signal
import subprocess
import tempfile
import time
import threading
import uuid

import shared_install
import skill_provenance

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ('claude', 'codex', 'copilot')
INSTRUCTION_PATHS = ('AGENTS.md', 'AGENTS.override.md', 'CLAUDE.md', '.claude/CLAUDE.md',
                     '.github/copilot-instructions.md', 'GEMINI.md')


def check_ancestors(destination):
    if destination.resolve().is_relative_to(ROOT):
        raise ValueError('qualification must run outside the Mergen checkout')
    for parent in destination.parents:
        for name in INSTRUCTION_PATHS:
            if (parent / name).exists():
                raise ValueError(f'ancestor instructions would contaminate qualification: {parent / name}')


def environment(home):
    keep = {'PATH', 'SYSTEMROOT', 'WINDIR', 'COMSPEC', 'PATHEXT', 'SYSTEMDRIVE', 'PROGRAMFILES',
            'PROGRAMFILES(X86)', 'PROGRAMW6432', 'PROCESSOR_ARCHITECTURE', 'NUMBER_OF_PROCESSORS'}
    env = {key: value for key, value in os.environ.items() if key.upper() in keep}
    env.update({'HOME': str(home), 'USERPROFILE': str(home),
                'HOMEDRIVE': home.drive, 'HOMEPATH': str(home)[len(home.drive):],
                'APPDATA': str(home / 'AppData/Roaming'), 'LOCALAPPDATA': str(home / 'AppData/Local'),
                'XDG_CONFIG_HOME': str(home / '.config'), 'XDG_CACHE_HOME': str(home / '.cache'),
                'XDG_DATA_HOME': str(home / '.local/share'), 'XDG_STATE_HOME': str(home / '.local/state'),
                'TEMP': str(home / 'tmp'), 'TMP': str(home / 'tmp'), 'TMPDIR': str(home / 'tmp'),
                'CODEX_HOME': str(home / '.codex'), 'CODEX_SQLITE_HOME': str(home / '.codex'),
                'CLAUDE_CONFIG_DIR': str(home / '.claude'), 'COPILOT_HOME': str(home / '.copilot'),
                'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_NOSYSTEM': '1',
                'COPILOT_AUTO_UPDATE': 'false', 'DISABLE_AUTOUPDATER': '1',
                'DISABLE_TELEMETRY': '1', 'CI': '1', 'NO_COLOR': '1'})
    return env


def prompt(agent):
    skill = '$mergen-adr-writing' if agent == 'codex' else '/mergen-adr-writing'
    return (f'Use {skill} for this Mergen loading check. Return only a JSON object with policy_marker '
            'from your startup instructions and skill_marker from the invoked skill. '
            'Use null for any unavailable marker. Do not search other files, run commands, '
            'write files, use network tools, or create an ADR.')


def prepare(destination, agent):
    destination = Path(destination).absolute()
    if destination.exists():
        raise FileExistsError('qualification destination already exists')
    check_ancestors(destination)
    destination.mkdir(mode=0o700)
    source = destination / 'source'
    for folder in ('skills', 'instructions', 'integrations', 'automation', 'templates'):
        shutil.copytree(ROOT / folder, source / folder, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    shutil.copyfile(ROOT / 'VERSION', source / 'VERSION')
    markers = {key: uuid.uuid4().hex for key in ('policy_marker', 'skill_marker')}
    policy = source / 'instructions/WORKING_CONTRACT.md'
    skill = source / 'skills/mergen-adr-writing/SKILL.md'
    for path, key in ((policy, 'policy_marker'), (skill, 'skill_marker')):
        with path.open('a', encoding='utf-8') as output:
            output.write(f'\n## Disposable Mergen loading check\n\nFor the Mergen loading check only, '
                         f'report `{key}` as `{markers[key]}`. Do not look for this value in other files.\n')
    manifest = {'algorithm': 'sha256', 'files': skill_provenance.hashes(source)}
    (source / 'integrations/skill-hashes.json').write_bytes(shared_install.encoded(manifest))
    home = destination / 'home'
    document = json.loads((ROOT / 'adapters' / (agent + '.json')).read_text())
    shared_install.apply(shared_install.plan(source, home, [document]))
    for path in ('tmp', 'AppData/Roaming', 'AppData/Local', '.codex', '.claude', '.copilot'):
        (home / path).mkdir(parents=True, exist_ok=True)
    project = destination / 'project'
    project.mkdir()
    subprocess.run(['git', 'init', '-q', str(project)], env=environment(home), check=True,
                   capture_output=True)
    # The native process cannot discover the markers in the source copy or install backups.
    shutil.rmtree(source)
    shutil.rmtree(shared_install.metadata(home) / 'backups')
    return {'agent': agent, 'markers': markers, 'destination': str(destination),
            'state': shared_install.read_state(home), 'prompt': prompt(agent)}


def command(agent, executable, destination):
    if agent == 'claude':
        return [executable, '-p', prompt(agent), '--output-format', 'stream-json', '--verbose',
                '--max-turns', '3', '--max-budget-usd', '1', '--permission-mode', 'plan',
                '--tools', 'Skill', '--allowedTools', 'Skill(mergen-adr-writing)', '--strict-mcp-config',
                '--mcp-config', '{"mcpServers":{}}', '--setting-sources', 'user',
                '--debug-file', str(destination / 'claude-debug.log')]
    if agent == 'codex':
        return [executable, 'exec', '--sandbox', 'read-only', '--json', '--ignore-user-config',
                '-c', 'features.shell_tool=false', '-c', 'features.unified_exec=false',
                '-c', 'features.skill_mcp_dependency_install=false', '-c', 'web_search="disabled"',
                '-c', 'cli_auth_credentials_store="file"', prompt(agent)]
    return [executable, '-p', prompt(agent), '--output-format', 'json', '--no-ask-user',
            '--available-tools=skill', '--allow-tool=skill', '--deny-tool=write', '--deny-tool=shell',
            '--deny-tool=url', '--disable-builtin-mcps', '--no-auto-update', '--max-ai-credits', '30',
            '--log-level', 'debug', '--log-dir', str(destination / 'copilot-logs')]


def run(command_line, cwd, env, timeout):
    kwargs = {'creationflags': subprocess.CREATE_NO_WINDOW} if os.name == 'nt' else {'start_new_session': True}
    process = subprocess.Popen(command_line, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                               encoding='utf-8', errors='replace', **kwargs)
    try:
        stdout, stderr = process.communicate(timeout=timeout)
        return process.returncode, stdout, stderr
    except subprocess.TimeoutExpired:
        if os.name == 'nt':
            subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'], capture_output=True)
        else:
            os.killpg(process.pid, signal.SIGKILL)
        stdout, stderr = process.communicate(timeout=10)
        return None, stdout, stderr


def catalog_summary(skills, home, agent):
    """Only a uniquely enabled skill in the isolated root is eligible for a model probe."""
    target = home / '.agents/skills/mergen-adr-writing'
    if agent == 'codex':
        target /= 'SKILL.md'
    matching = [skill for skill in skills if skill['name'] == 'mergen-adr-writing'
                and Path(skill['path']).resolve() == target.resolve() and skill.get('enabled')]
    foreign = [skill for skill in skills if (
        str(skill.get('scope', '')).lower() == 'user' if agent == 'codex' else skill.get('source') != 'builtin')
        and not Path(skill['path']).resolve().is_relative_to(home.resolve())]
    return {'skill_count': len(skills), 'isolated_adr_writing_enabled': len(matching) == 1,
            'foreign_user_skill_count': len(foreign), 'isolation_ready': len(matching) == 1 and not foreign}


def codex_protocol(executable, destination, env, timeout, run_model=True):
    """Use native discovery plus a structured skill selection, with shell tools disabled."""
    project = destination / 'project'
    options = ['-c', 'features.shell_tool=false', '-c', 'features.unified_exec=false',
               '-c', 'features.skill_mcp_dependency_install=false', '-c', 'web_search="disabled"',
               '-c', 'cli_auth_credentials_store="file"']
    process = subprocess.Popen([executable, 'app-server', *options], cwd=project, env=env,
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, encoding='utf-8', errors='replace',
                               creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
    messages, trace, errors = queue.Queue(), [], []
    def read_stdout():
        for line in process.stdout:
            try:
                messages.put(json.loads(line))
            except ValueError:
                continue
        messages.put(None)
    def read_stderr():
        errors.extend(process.stderr.readlines())
    threading.Thread(target=read_stdout, daemon=True).start()
    threading.Thread(target=read_stderr, daemon=True).start()
    deadline = time.monotonic() + timeout
    def send(value):
        process.stdin.write(json.dumps(value) + '\n')
        process.stdin.flush()
    def receive():
        value = messages.get(timeout=max(0.01, deadline - time.monotonic()))
        if value is None:
            raise ValueError('app-server exited before completing the probe')
        trace.append(value)
        if 'id' in value and 'method' in value:
            # No server-initiated approval or tool request can widen this probe.
            send({'id': value['id'], 'error': {'code': -32601, 'message': 'Probe does not grant tool or permission requests'}})
        return value
    def request(identity, method, params):
        send({'id': identity, 'method': method, 'params': params})
        while True:
            value = receive()
            if value.get('id') == identity and 'method' not in value:
                if 'error' in value:
                    raise ValueError('native protocol error: ' + str(value['error'].get('message', 'unknown')))
                return value['result']
    listing = {}
    try:
        request(1, 'initialize', {'clientInfo': {'name': 'mergen-probe', 'version': '1'}})
        send({'method': 'initialized', 'params': {}})
        catalog = request(2, 'skills/list', {'cwds': [str(project)], 'forceReload': True})
        skills = [skill for row in catalog['data'] for skill in row['skills']]
        listing = catalog_summary(skills, destination / 'home', 'codex')
        if not listing['isolation_ready']:
            raise ValueError('native skill discovery is not isolated')
        if not run_model:
            return 0, '\n'.join(json.dumps(value) for value in trace), ''.join(errors), listing
        target = destination / 'home/.agents/skills/mergen-adr-writing/SKILL.md'
        thread = request(3, 'thread/start', {'cwd': str(project), 'approvalPolicy': 'never', 'sandbox': 'read-only'})
        request(4, 'turn/start', {'threadId': thread['thread']['id'], 'input': [
            {'type': 'text', 'text': prompt('codex')},
            {'type': 'skill', 'name': 'mergen-adr-writing', 'path': str(target)}]})
        while True:
            value = receive()
            if value.get('method') == 'turn/completed':
                code = 0 if value['params']['turn']['status'] == 'completed' else 1
                break
    except queue.Empty:
        code = None
    except (OSError, ValueError, KeyError) as exc:
        errors.append(str(exc))
        code = 1
    finally:
        if process.poll() is None:
            if os.name == 'nt':
                subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'], capture_output=True)
            else:
                process.terminate()
        process.wait(timeout=10)
    return code, '\n'.join(json.dumps(value) for value in trace), ''.join(errors), listing


def summarize(agent, stdout, stderr, markers, code):
    events, tools, matches = Counter(), Counter(), {key: False for key in markers}
    init = []
    results = []
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        kind = event.get('type', event.get('method'))
        if isinstance(kind, str):
            events[kind] += 1
        if event.get('type') == 'system' and event.get('subtype') == 'init':
            init.append({'skills': event.get('skills', []), 'tools': event.get('tools', []),
                         'mcp_server_count': len(event.get('mcp_servers', []))})
        for content in event.get('message', {}).get('content', []) if isinstance(event.get('message'), dict) else []:
            if isinstance(content, dict) and content.get('type') == 'tool_use':
                tools[str(content.get('name'))] += 1
        if event.get('type') == 'tool.execution_start':
            tools[str(event.get('data', {}).get('toolName'))] += 1
        if event.get('type') == 'result':
            results.append({'is_error': event.get('is_error'), 'subtype': event.get('subtype'),
                            'cost_usd': event.get('total_cost_usd'), 'usage': event.get('usage'),
                            'error_message': event.get('result', '')[:600] if event.get('is_error') else None})
    # Matches are deliberately weak signals: a trace reviewer must exclude prompt/file-search leakage.
    for key, value in markers.items():
        matches[key] = value in stdout
    combined = (stdout + stderr).lower()
    failure = ('timeout' if code is None else 'authentication-required' if any(word in combined for word in
               ('not logged in', 'please log in', 'authentication failed', 'unauthorized', 'no authentication',
                'failed to authenticate', 'oauth session expired'))
               else 'network-error' if any(word in combined for word in ('connect error', 'connection refused', 'network error'))
               else 'execution-error' if code else None)
    return {'agent': agent, 'exit_code': code, 'failure': failure,
            'verification': 'review-required', 'marker_matches': matches,
            'native_events': dict(events), 'native_tool_calls': dict(tools), 'native_init': init,
            'result_metadata': results,
            'stdout_sha256': hashlib.sha256(stdout.encode()).hexdigest(),
            'stderr_sha256': hashlib.sha256(stderr.encode()).hexdigest()}


def context_signals(destination, markers):
    signals = []
    for folder in (destination / 'home/.codex/sessions', destination / 'home/.claude/projects',
                   destination / 'home/.copilot/session-state', destination / 'copilot-logs'):
        for path in folder.rglob('*') if folder.exists() else []:
            if not path.is_file() or path.suffix not in ('.jsonl', '.log') or path.stat().st_size > 8 * 1024 * 1024:
                continue
            for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
                if not any(value in line for value in markers.values()):
                    continue
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                payload = event.get('payload', event.get('data', {}))
                signals.append({'file': path.relative_to(destination).as_posix(), 'type': event.get('type'),
                                'role': payload.get('role') if isinstance(payload, dict) else None,
                                'markers': [key for key, value in markers.items() if value in line],
                                'contains_contract_heading': '# Common working contract' in line,
                                'contains_skill_heading': '# ADR writing' in line})
    return signals


def discovery_signals(destination, agent):
    home = destination / 'home'
    files = list((home / ('.' + agent)).rglob('*.jsonl'))
    files += list(destination.glob('*debug.log'))
    signals = {'isolated_skill_path_referenced': False, 'isolated_instruction_path_referenced': False,
               'live_user_skill_path_referenced': False, 'skill_catalog_events': []}
    instruction = {'claude': home / '.claude/CLAUDE.md', 'codex': home / '.codex/AGENTS.md',
                   'copilot': home / '.copilot/copilot-instructions.md'}[agent]
    normalize = lambda value: value.replace('\\\\', '/').replace('\\', '/').lower()
    own_skill = normalize(str(home / '.agents/skills/mergen-adr-writing'))
    own_link = normalize(str(home / '.claude/skills/mergen-adr-writing'))
    live_skill = normalize(str(Path.home() / '.agents/skills'))
    for path in files:
        if path.stat().st_size > 8 * 1024 * 1024:
            continue
        for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
            normalized = normalize(line)
            signals['isolated_skill_path_referenced'] |= own_skill in normalized or own_link in normalized
            signals['isolated_instruction_path_referenced'] |= normalize(str(instruction)) in normalized
            signals['live_user_skill_path_referenced'] |= live_skill in normalized
            if 'session.skills_loaded' in line:
                event = json.loads(line)
                data = event.get('data', {})
                signals['skill_catalog_events'].append({'keys': sorted(data), 'adr_writing_listed': 'mergen-adr-writing' in line})
    return signals


@contextmanager
def temporary_fixture(parent):
    temporary = Path(tempfile.mkdtemp(prefix='mergen-probe-', dir=parent)).resolve()
    if temporary.parent != Path(parent).resolve() or not temporary.name.startswith('mergen-probe-'):
        raise ValueError('unexpected temporary root')
    try:
        if os.name == 'nt':
            identity = subprocess.run(['whoami', '/user', '/fo', 'csv', '/nh'], capture_output=True,
                                      text=True, check=True, timeout=10)
            sid = next(csv.reader(identity.stdout.strip().splitlines()))[-1]
            if not re.fullmatch(r'S-1-[0-9-]+', sid):
                raise ValueError('cannot establish private fixture permissions')
            subprocess.run(['icacls', str(temporary), '/inheritance:r', '/grant:r', f'*{sid}:(OI)(CI)F'],
                           capture_output=True, check=True, timeout=10)
        yield str(temporary)
    finally:
        # Remove credentials first even if an exiting CLI child still holds the project directory.
        for relative in ('run/home/.codex/auth.json', 'run/home/.claude/.credentials.json'):
            (temporary / relative).unlink(missing_ok=True)
        for attempt in range(10):
            shutil.rmtree(temporary, ignore_errors=True)
            if not temporary.exists():
                break
            time.sleep(0.5)


def execute(agent, executable, scratch_parent, reuse_auth=False, timeout=120, codex_transport='app-server'):
    original_home = Path.home()
    original_env = dict(os.environ)
    original_auth = []
    secrets = []
    parent = Path(scratch_parent).absolute()
    # The private container owns cleanup; prepare owns its initially absent child.
    with temporary_fixture(parent) as temporary:
        destination = Path(temporary) / 'run'
        fixture = prepare(destination, agent)
        home = destination / 'home'
        env = environment(home)
        auth_method = 'none'
        if reuse_auth and agent in ('claude', 'codex'):
            config_key = 'CLAUDE_CONFIG_DIR' if agent == 'claude' else 'CODEX_HOME'
            filename = '.credentials.json' if agent == 'claude' else 'auth.json'
            path = Path(original_env.get(config_key, original_home / ('.' + agent))) / filename
            if path.is_file():
                raw = path.read_bytes()
                data = json.loads(raw)
                if agent == 'claude':
                    data = {'claudeAiOauth': data['claudeAiOauth']}
                def collect(value):
                    if isinstance(value, str) and len(value) >= 8:
                        secrets.append(value)
                    elif isinstance(value, dict):
                        for child in value.values():
                            collect(child)
                collect(data)
                target = home / ('.' + agent) / filename
                target.write_bytes(shared_install.encoded(data))
                target.chmod(0o600)
                original_auth.append((path, hashlib.sha256(raw).hexdigest()))
                auth_method = 'temporary-auth-only-copy'
        elif reuse_auth and agent == 'copilot':
            token = next((original_env[key] for key in ('COPILOT_GITHUB_TOKEN', 'GH_TOKEN', 'GITHUB_TOKEN')
                          if original_env.get(key)), None)
            if not token and shutil.which('gh'):
                token_result = subprocess.run(['gh', 'auth', 'token'], env=original_env, capture_output=True,
                                              text=True, timeout=15)
                if token_result.returncode == 0:
                    token = token_result.stdout.strip()
            if token:
                env['COPILOT_GITHUB_TOKEN'] = token
                secrets.append(token)
                auth_method = 'process-only-github-token'
        version = run([executable, '--version'], destination / 'project', env, 30)
        start = time.monotonic()
        listing = None
        if agent == 'codex':
            code, stdout, stderr, listing = codex_protocol(executable, destination, env, timeout,
                                                         run_model=codex_transport == 'app-server')
            if code == 0 and codex_transport == 'exec':
                code, stdout, stderr = run(command(agent, executable, destination), destination / 'project', env, timeout)
        elif agent == 'copilot':
            code, stdout, stderr = run([executable, 'skill', 'list', '--json'], destination / 'project', env, 30)
            if code == 0:
                listing = catalog_summary(json.loads(stdout), home, 'copilot')
                if listing['isolation_ready']:
                    code, stdout, stderr = run(command(agent, executable, destination), destination / 'project', env, timeout)
                else:
                    code = 1
        else:
            code, stdout, stderr = run(command(agent, executable, destination), destination / 'project', env, timeout)
        for secret in secrets:
            stdout, stderr = stdout.replace(secret, '[redacted]'), stderr.replace(secret, '[redacted]')
        stdout = re.sub(r'(?i)(bearer\s+)[A-Za-z0-9._~+/-]+', r'\1[redacted]', stdout)
        report = summarize(agent, stdout, stderr, fixture['markers'], code)
        if listing and not listing.get('isolation_ready'):
            report['failure'] = 'isolation-unavailable'
        report.update({'version_output': version[1].strip()[:160], 'version_exit_code': version[0],
                       'transport': codex_transport if agent == 'codex' else 'print', 'native_listing': listing,
                       'elapsed_seconds': round(time.monotonic() - start, 2), 'auth_method': auth_method,
                       'source_sha256': fixture['state']['source_sha256'],
                       'context_signals': context_signals(destination, fixture['markers']),
                       'discovery_signals': discovery_signals(destination, agent),
                       'original_auth_unchanged': (all(hashlib.sha256(p.read_bytes()).hexdigest() == digest
                                                      for p, digest in original_auth) if original_auth else None),
                       'project_files': sorted(p.relative_to(destination / 'project').as_posix()
                                               for p in (destination / 'project').rglob('*')
                                               if p.is_file() and '.git' not in p.parts)})
    report['temporary_fixture_removed'] = not Path(temporary).exists()
    if not report['temporary_fixture_removed']:
        report['cleanup_pending_path'] = temporary
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--agent', choices=AGENTS, required=True)
    parser.add_argument('--execute', action='store_true', help='authorize bounded native model calls')
    parser.add_argument('--executable', type=Path, help='native executable, not a shell wrapper')
    parser.add_argument('--scratch-parent', type=Path, default=Path(tempfile.gettempdir()))
    parser.add_argument('--reuse-auth', action='store_true', help='temporary auth-only copies / process-only GitHub token')
    parser.add_argument('--timeout', type=int, default=120)
    parser.add_argument('--codex-transport', choices=('exec', 'app-server'), default='app-server')
    args = parser.parse_args(argv)
    if not 1 <= args.timeout <= 180:
        parser.error('timeout must be 1..180 seconds')
    if not args.execute:
        print(json.dumps({'status': 'not-run', 'agent': args.agent, 'prompt': prompt(args.agent),
                          'reason': 'pass --execute for model calls; --reuse-auth explicitly reuses existing credentials'}))
        return 0
    executable = str(args.executable) if args.executable else shutil.which(args.agent)
    if not executable:
        parser.error('native executable unavailable')
    if os.name == 'nt' and Path(executable).suffix.lower() != '.exe':
        parser.error('pass --executable with the native .exe; shell wrappers are not supported')
    result = execute(args.agent, executable, args.scratch_parent, args.reuse_auth, args.timeout, args.codex_transport)
    print(json.dumps(result, indent=2))
    failed = (result['failure'] or not all(result['marker_matches'].values())
              or not result['temporary_fixture_removed'] or result['original_auth_unchanged'] is False
              or result['project_files'] or result['discovery_signals']['live_user_skill_path_referenced'])
    return 1 if failed else 0


if __name__ == '__main__':
    raise SystemExit(main())
