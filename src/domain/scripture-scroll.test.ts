import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import test from "node:test";
import { SCROLL_CARDS } from "../content/scripture-scroll.ts";
import jonah4 from "../content/scripture/web-jonah-4.json" with { type: "json" };
import { selectedScope, VISITOR_HUMAN_GRAPH } from "../content/visitor-human-story.ts";
import { isProductionReadyMedia } from "./media.ts";
import { SCROLL_BODY_WORD_LIMIT, SCROLL_CATEGORIES } from "./scripture-scroll.ts";

const manifest = [
  ["genesis-1-1", "scripture"],
  ["perpetua", "witness"],
  ["jonah-beneath-the-vine", "art"],
  ["psalm-8-3-4", "scripture"],
  ["what-survives", "reflection"],
  ["james-brother-of-jesus", "witness"],
  ["mothers-kiss", "art"],
  ["mark-8-36", "scripture"],
  ["pliny-and-the-early-christians", "witness"],
  ["lachish-relief", "art"],
  ["psalm-90-12", "scripture"],
  ["jonah-4-and-mercy", "reflection"],
] as const;

const sha256 = (bytes: Buffer) => `sha256:${createHash("sha256").update(bytes).digest("hex")}`;
const plainText = (text: string) => text.replace(/\s+/g, " ").trim();

test("the scroll keeps the 12-card editorial order, stable slugs, and category counts", () => {
  assert.deepEqual(SCROLL_CARDS.map(card => [card.slug, card.category]), manifest);
  assert.deepEqual(SCROLL_CATEGORIES.map(category => SCROLL_CARDS.filter(card => card.category === category).length), [4, 3, 3, 2]);
  assert.equal(new Set(SCROLL_CARDS.map(card => card.slug)).size, SCROLL_CARDS.length);
  for (const card of SCROLL_CARDS) assert.match(card.slug, /^[a-z0-9]+(?:-[a-z0-9]+)*$/);
});

test("each card has short, sourced editorial copy and a draft review record", () => {
  for (const card of SCROLL_CARDS) {
    assert.ok(card.title.trim() && card.body.trim(), card.slug);
    assert.ok(plainText(card.body).split(" ").length <= SCROLL_BODY_WORD_LIMIT, card.slug);
    assert.doesNotMatch(card.body, /\b(?:delve|tapestry|profound journey|beacon of hope|unlock|testament to|in today['’]s fast-paced world|timeless reminder)\b/i, card.slug);
    assert.deepEqual(card.review, { status: "draft" }, card.slug);
    assert.ok(card.sources.length, card.slug);
    assert.equal(new Set(card.sources.map(source => source.id)).size, card.sources.length, card.slug);
    for (const source of card.sources) {
      assert.ok([source.id, source.title, source.locator, source.kind, source.edition, source.rights, source.limits].every(value => value.trim()), source.id);
      assert.equal(new URL(source.url).protocol, "https:", source.id);
      assert.match(source.checkedAt, /^\d{4}-\d{2}-\d{2}$/);
    }
  }
});

test("related cards resolve and each encounter link has a selected static destination", () => {
  const slugs = new Set(SCROLL_CARDS.map(card => card.slug));
  const routeByPath = new Map(selectedScope.routes.map(route => [route.route, route]));
  const entryIds = new Set(VISITOR_HUMAN_GRAPH.entries.map(entry => entry.id));
  for (const card of SCROLL_CARDS) {
    assert.ok(card.related.length >= 1 && card.related.length <= 2, card.slug);
    assert.equal(new Set(card.related).size, card.related.length, card.slug);
    for (const slug of card.related) assert.ok(slug && slug !== card.slug && slugs.has(slug), `${card.slug}: ${slug}`);
    if (!card.encounterPath) continue;
    const route = routeByPath.get(card.encounterPath);
    assert.ok(route && (route.maturity === "complete" || route.maturity === "provisional"), card.encounterPath);
    const entry = card.encounterPath.match(/^\/human-story\/([^/]+)\/$/)?.[1];
    if (entry) assert.ok(entryIds.has(entry), card.encounterPath);
    const page = entry ? "/human-story/[entry]/" : card.encounterPath;
    assert.ok(existsSync(new URL(`../app${page}page.tsx`, import.meta.url)), card.encounterPath);
  }
});

test("all BSB quotations match the SHA-256-verified HelloAO chapter snapshots exactly", () => {
  const references = [
    ["GEN", 1, 1, 1], ["PSA", 8, 3, 4], ["MRK", 8, 36, 36], ["PSA", 90, 12, 12],
  ];
  const cards = SCROLL_CARDS.filter(card => card.category === "scripture");
  assert.deepEqual(cards.map(({ scripture }) => [
    scripture.book, scripture.chapter, scripture.firstVerse, scripture.lastVerse,
  ]), references);
  for (const { slug, scripture, sources } of cards) {
    const { book, chapter, firstVerse, lastVerse, sourceId } = scripture;
    assert.equal(scripture.translationId, "BSB");
    assert.equal(scripture.rightsUrl, "https://berean.bible/licensing.htm");
    assert.match(scripture.rightsStatement, /public domain/);
    const source = sources.find(record => record.id === sourceId);
    assert.ok(source, slug);
    assert.equal(source.kind, "scripture");
    assert.equal(source.checkedAt, scripture.retrievedAt);
    assert.equal(source.rights, scripture.rightsStatement);
    const chapterPath = `/api/BSB/${book}/${chapter}.json`;
    assert.equal(source.url, `https://bible.helloao.org${chapterPath}`);

    // These files retain the raw response bytes from the chapter URLs, including publisher layout.
    const bytes = readFileSync(new URL(`../content/scripture/${sourceId}.json`, import.meta.url));
    assert.equal(sha256(bytes), scripture.checksum, sourceId);
    const pinned: {
      translation: { id: string };
      book: { id: string };
      thisChapterLink: string;
      chapter: { number: number; content: { type: string; number: number; content: (string | { text: string; poem?: number })[] }[] };
    } = JSON.parse(bytes.toString("utf8"));
    assert.deepEqual([pinned.translation.id, pinned.book.id, pinned.chapter.number, pinned.thisChapterLink], ["BSB", book, chapter, chapterPath]);
    const verses = pinned.chapter.content.filter(item => item.type === "verse" && item.number >= firstVerse && item.number <= lastVerse);
    assert.deepEqual(verses.map(verse => verse.number), Array.from({ length: lastVerse - firstVerse + 1 }, (_, index) => firstVerse + index));
    assert.deepEqual(scripture.verses, verses.map(verse => {
      // In these selections prose is a single segment and each poem segment is a line.
      assert.ok(verse.content.length === 1 || verse.content.every(part => typeof part !== "string" && part.poem), slug);
      return { number: verse.number, text: verse.content.map(part => typeof part === "string" ? part : part.text).join("\n") };
    }), slug);
  }
});

test("verbatim Scripture stays separate from editorial copy and reference-only links", () => {
  const quotedVerses = SCROLL_CARDS.flatMap(card => card.category === "scripture" ? card.scripture.verses : []);
  const bodyBasis = {
    scripture: ["editorial-reflection"],
    witness: ["historical-evidence"],
    art: ["artistic-reception", "historical-evidence"],
    reflection: ["editorial-reflection"],
  };
  for (const card of SCROLL_CARDS) {
    assert.ok(bodyBasis[card.category].includes(card.bodyBasis), card.slug);
    for (const verse of quotedVerses) assert.ok(!plainText(card.body).includes(plainText(verse.text)), card.slug);
    if (card.category === "scripture") continue;
    assert.equal(card.scripture?.verses, undefined, card.slug);
    if (card.scripture) {
      const { translationId, book, chapter, sourceId, firstVerse, lastVerse } = card.scripture;
      assert.deepEqual([translationId, book, chapter, sourceId], ["WEB-engwebp", "JON", 4, "web-jonah-4"]);
      assert.ok(firstVerse > 0 && firstVerse <= lastVerse && lastVerse <= jonah4.verses.length, card.slug);
      assert.ok(card.sources.some(source => source.id === sourceId && source.kind === "scripture" && source.url === jonah4.sourceUrl), card.slug);
    }
  }
});

test("the three art cards reuse local, rights-verified images with their original provenance", () => {
  const art = SCROLL_CARDS.filter(card => card.category === "art");
  assert.deepEqual(art.map(card => [card.media?.id, card.media?.class, card.media?.license]), [
    ["cma-jonah-gourd-vine", "artistic-depiction", "CC0-1.0"],
    ["cassatt-kiss", "artistic-depiction", "CC0-1.0"],
    ["siege", "historical-artifact", "CC-BY-SA-4.0"],
  ]);
  for (const card of SCROLL_CARDS) {
    if (card.category === "art") assert.ok(card.media, card.slug);
    if (!card.media) continue;
    const media = card.media;
    assert.ok(isProductionReadyMedia(media), media.id);
    assert.equal(media.reviewStatus, "rights-verified", media.id);
    assert.equal(new URL(media.rightsUrl).protocol, "https:", media.id);
    assert.equal(new URL(media.sourceRecordUrl).protocol, "https:", media.id);
    assert.equal(sha256(readFileSync(new URL(`../../public${media.localPath}`, import.meta.url))), media.checksum, media.id);
    if (media.license === "CC-BY-SA-4.0") {
      assert.equal(media.rightsUrl, "https://creativecommons.org/licenses/by-sa/4.0/");
      assert.match(media.requiredAttribution, /Zunkir.*Wikimedia Commons.*CC BY-SA 4\.0.*WebP/);
    }
  }
});
