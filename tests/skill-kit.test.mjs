import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile, readdir } from 'node:fs/promises';

const read = name => readFile(new URL('../' + name, import.meta.url), 'utf8');
const kit = 'https://github.com/ZeyuYan66/eng-media-skillkit';
const legacy = 'eng-media-skillkit/';

test('both languages link to the maintained kit and an immutable v1.2 snapshot', async () => {
  for (const path of ['README.md', 'README.zh-CN.md', legacy + 'README.md', legacy + 'README.en.md']) {
    const doc = await read(path);
    assert.ok(doc.includes(kit + '/releases/latest)'), path);
    assert.ok(doc.includes(kit + '/blob/main/docs/SKILLS.md)'), path);
    assert.doesNotMatch(doc, /\/main\/(?:eng-media-skillkit\/)?downloads\/.*\.zip/);
    if (path.startsWith(legacy)) {
      assert.ok(doc.includes(kit + '/releases/download/v1.2.0/eng-media-skillkit-v1.2.0.zip)'), path);
      assert.match(doc, /codex-config-lens\/tree\/[0-9a-f]{40}\/eng-media-skillkit\)/);
    }
  }
});

test('all historical ZIPs have download links and checksums without a second bundled copy', async () => {
  const dir = legacy + 'downloads/';
  const page = await read(dir + 'README.md');
  const lines = (await read(dir + 'SHA256SUMS.txt')).trim().split(/\r?\n/);
  assert.equal(lines.length, 7);
  for (const line of lines) {
    assert.match(line, /^[a-f0-9]{64}  eng-media-skillkit-v\d+\.\d+\.\d+\.zip$/);
    assert.ok(page.includes('/' + line.slice(66) + ')'));
  }
  const entries = await readdir(new URL('../' + legacy, import.meta.url), { recursive: true });
  assert.ok(!entries.some(name => /\.(?:zip|tar\.xz)$/i.test(name) || name === 'skills'));
});
