import tempfile
from pathlib import Path
from nemoguardrails import RailsConfig

with tempfile.TemporaryDirectory() as tmpdir:
    p = Path(tmpdir)
    (p / 'config.yml').write_text('''
models:
  - type: main
    engine: google-genai
    model: gemini-3.1-flash-lite
rails:
  input:
    flows: []
''', encoding='utf-8')
    (p / 'rails.co').write_text('define user express greeting\n  "hello"\n', encoding='utf-8')
    (p / '__init__.py').write_text('', encoding='utf-8')
    (p / 'manager.py').write_text('# manager', encoding='utf-8')
    cfg = RailsConfig.from_path(str(p))
    print('from_path loaded successfully!')
