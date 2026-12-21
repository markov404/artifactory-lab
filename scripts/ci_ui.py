"""Проверка настоящего интерфейса Artifactory в одноразовом CI-стенде."""
import json
import os
from pathlib import Path
import re
import sys
import time

from playwright.sync_api import sync_playwright

OUT = Path('reports/evidence')
OUT.mkdir(parents=True, exist_ok=True)


def snapshot(page, name):
    state = page.evaluate('''() => ({url:location.href, text:document.body.innerText,
      inputs:[...document.querySelectorAll('input')].map(e=>({type:e.type,name:e.name,id:e.id,placeholder:e.placeholder})),
      buttons:[...document.querySelectorAll('button')].map(e=>({text:e.innerText,title:e.title,disabled:e.disabled})),
      links:[...document.querySelectorAll('a')].map(e=>({text:e.innerText,href:e.getAttribute('href')}))})''')
    text = json.dumps(state, ensure_ascii=False, indent=2)
    for key in ('ART_PASSWORD', 'DEVELOPER_PASSWORD'):
        text = text.replace(os.environ[key], '[REDACTED]')
    (OUT / f'{name}.json').write_text(text, encoding='utf-8')
    page.screenshot(path=str(OUT / f'{name}.png'), full_page=True)
    print(name, text[:10000], flush=True)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', headless=True)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000})
        page.set_default_timeout(30000)
        try:
            page.goto('http://localhost:8082/ui/', wait_until='networkidle')
            snapshot(page, 'ui-login')
            user = page.locator('input[name="user"], input[name="username"], input#user')
            if not user.count():
                user = page.locator('input[type="text"]')
            user.first.fill('admin')
            page.locator('input[type="password"]').first.fill('password')
            page.get_by_role('button', name=re.compile(r'^(Log In|Login|Sign In)$', re.I)).click()
            page.wait_for_timeout(5000)
            snapshot(page, 'ui-after-login')
            actions = json.loads(os.environ.get('UI_ACTIONS', '[]'))
            for index, action in enumerate(actions):
                if 'click' in action:
                    page.get_by_role('button', name=action['click'], exact=True).click()
                elif 'text' in action:
                    page.get_by_text(action['text'], exact=True).click()
                elif 'selector' in action:
                    page.locator(action['selector']).click()
                elif 'fill' in action:
                    value = os.environ[action['secret']] if 'secret' in action else action['value']
                    page.locator(action['fill']).fill(value)
                elif 'goto' in action:
                    page.goto('http://localhost:8082' + action['goto'], wait_until='networkidle')
                page.wait_for_timeout(1500)
                snapshot(page, f'ui-step-{index + 1:02d}')
            if len(sys.argv) > 1 and sys.argv[1] == 'full':
                raise RuntimeError('UI setup must be verified before the full run')
        except Exception:
            snapshot(page, 'ui-error')
            raise
        finally:
            browser.close()


if __name__ == '__main__':
    main()
