"""Provider adapters: manual handoff only; no network or credentials."""
from dataclasses import dataclass, asdict
@dataclass(frozen=True)
class Provider:
    name: str
    homepage: str
    mode: str = 'manual'
    automatic: bool = False

REGISTRY = {
    'ChatGPT': Provider('ChatGPT','https://chatgpt.com/'),
    'Codex': Provider('Codex','https://chatgpt.com/codex'),
    'Gemini': Provider('Gemini','https://gemini.google.com/'),
}
def capabilities():
    return [asdict(p) for p in REGISTRY.values()]

def prepare_dispatch(package):
    provider=REGISTRY.get(package['provider'])
    if not provider:
        raise ValueError('Provider not supported by this adapter')
    lines=[f"Project: {package['project']}",f"Role: {package['name']}",package['context'],'Pending tasks:']
    lines.extend(f"- P{t['priority']} [{t['status']}] {t['description']}" for t in package['tasks'])
    if provider.name=='Codex':
        lines.extend(['Review repository coordination and authorized scope before editing.','Verify branch and HEAD; run available tests; report actual results.','Publish changes for review; do not merge without authorization.'])
    return {'provider':provider.name,'url':provider.homepage,'prompt':'\n'.join(lines),'status':'manual_required','network_used':False}
