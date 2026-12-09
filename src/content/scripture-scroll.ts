import lachishMedia from "../../public/media/lachish/manifest.json" with { type: "json" };
import type { HumanSource } from "../domain/human-story.ts";
import { MEDIA_CLASSES, REVIEW_STATUSES } from "../domain/media.ts";
import type { ScrollCard, ScrollCardMedia, ScrollScriptureQuotation } from "../domain/scripture-scroll.ts";
import type { Review } from "../domain/story.ts";
import interiors from "./human-story-interior-media.json" with { type: "json" };
import { SAINT_SOURCES } from "./human-story-saints.ts";
import { JAMES_SOURCES } from "./james.ts";
import { JONAH_PROVISIONAL_MEDIA } from "./jonah-media.ts";
import lachishSources from "./lachish/sources.json" with { type: "json" };
import { PLINY_SOURCES } from "./pliny.ts";
import jonah4 from "./scripture/web-jonah-4.json" with { type: "json" };

function required<T extends { id: string }>(records: readonly T[], id: string): T {
  const record = records.find(candidate => candidate.id === id);
  if (!record) throw new Error(`Scroll card source record is missing: ${id}`);
  return record;
}

const jonahMedia: ScrollCardMedia = {
  ...required(JONAH_PROVISIONAL_MEDIA, "cma-jonah-gourd-vine"),
  rightsUrl: "https://www.clevelandart.org/open-access",
};

const cassatt = required(interiors, "cassatt-kiss");
const siege = required(lachishMedia.assets, "siege");
const siegeImage = siege.derivatives.find(image => image.localPath === "public/media/lachish/siege-720.webp");
if (!siegeImage) throw new Error("The scroll requires the 720px Lachish relief derivative");

// These two manifests use display-form license names and different local path conventions.
function scrollMedia(
  asset: typeof cassatt | typeof siege,
  rightsUrl: string,
): ScrollCardMedia {
  const mediaClass = MEDIA_CLASSES.find(value => value === asset.class);
  const reviewStatus = REVIEW_STATUSES.find(value => value === asset.reviewStatus);
  if (!mediaClass || !reviewStatus || !asset.originalAssetUrl) {
    throw new Error(`Invalid scroll media record: ${asset.id}`);
  }
  const license = asset.license === "CC0" ? "CC0-1.0"
    : asset.license === "CC BY-SA 4.0" ? "CC-BY-SA-4.0"
    : asset.license;
  return {
    ...asset,
    class: mediaClass,
    reviewStatus,
    license,
    originalAssetUrl: asset.originalAssetUrl,
    rightsUrl,
    localPath: asset.localPath.replace(/^public\//, "/"),
    checksum: asset.checksum.startsWith("sha256:") ? asset.checksum : `sha256:${asset.checksum}`,
  };
}

const cassattMedia = scrollMedia(cassatt, "https://www.nga.gov/terms-and-notices#open-access-policy");
const lachishRelief = scrollMedia({ ...siege, ...siegeImage }, "https://creativecommons.org/licenses/by-sa/4.0/");

const passion = required(SAINT_SOURCES, "passion-perpetua");
const pliny = required(PLINY_SOURCES, "pliny-encounter-melmoth");
const reliefRecord = required(lachishSources.sources, "bm-siege");
const jonahSource: HumanSource = {
  id: "web-jonah-4",
  title: "Jonah 4 · World English Bible",
  url: jonah4.sourceUrl,
  locator: "Jonah 4:1–11, especially 4:6–11",
  kind: "scripture",
  edition: jonah4.sourceVersion,
  checkedAt: jonah4.retrievedAt,
  rights: "Public domain",
  limits: "The chapter describes Jonah’s anger and the Lord’s question. It leaves Jonah’s reply unwritten and does not settle the plant’s species.",
};

const retrievedAt = "2026-12-08";
const rightsStatement = "Berean Standard Bible text, placed in the public domain on April 30, 2023.";
const rightsUrl = "https://berean.bible/licensing.htm";
const bsbChapters = {
  "GEN/1": "d1848482b6085d92df8be2af09d0af774af012fecf0f9db18800b1539495d579",
  "PSA/8": "3b58e79b39d0173f772806ab8d5eb1fb0f89f41be69d2d1c8035edfc931966eb",
  "MRK/8": "b8198737aeb4b333203518cd5549b6b7e092eaaa265bdd1c2c354abf7bb1d9af",
  "PSA/90": "dd9c0fe3b0c49560aec1990d8edfa81b2a883caf92bfdcbf8219f168199b08d9",
} as const;

function bsb(
  chapterId: keyof typeof bsbChapters,
  locator: string,
  limits: string,
  verses: readonly [ScrollScriptureQuotation["verses"][number], ...ScrollScriptureQuotation["verses"]],
): { scripture: ScrollScriptureQuotation; sources: readonly [HumanSource] } {
  const [book, chapter] = chapterId.split("/");
  const sourceId = `bsb-${book.toLowerCase()}-${chapter}`;
  return {
    scripture: {
      book, chapter: Number(chapter), firstVerse: verses[0].number, lastVerse: verses[verses.length - 1].number,
      translationId: "BSB", sourceId, retrievedAt, checksum: `sha256:${bsbChapters[chapterId]}`,
      rightsStatement, rightsUrl, verses,
    },
    sources: [{
      id: sourceId,
      title: `${locator} · Berean Standard Bible`,
      url: `https://bible.helloao.org/api/BSB/${chapterId}.json`,
      locator,
      kind: "scripture",
      edition: `Berean Standard Bible (BSB), HelloAO chapter snapshot ${retrievedAt}`,
      checkedAt: retrievedAt,
      rights: rightsStatement,
      limits,
    }],
  };
}

const review = { status: "draft" } as const satisfies Review;

/** AI-assisted editorial drafts for creator review. These records carry no creator byline. */
export const SCROLL_CARDS: readonly ScrollCard[] = [
  {
    slug: "genesis-1-1", category: "scripture", title: "Genesis 1:1",
    body: "Genesis opens with a single sentence about the origin of everything it will go on to name. Before light, land, or living creatures enter the story, God is already the subject of its first action.",
    bodyBasis: "editorial-reflection", review,
    ...bsb("GEN/1", "Genesis 1:1", "The opening verse names God as creator. The rest of Genesis 1 supplies the sequence of images.", [
      { number: 1, text: "In the beginning God created the heavens and the earth." },
    ]),
    related: ["psalm-8-3-4"],
  },
  {
    slug: "perpetua", category: "witness", title: "Perpetua",
    body: "In the prison account attributed to Perpetua, a mother worries about her infant son. When the boy is brought to her, she nurses him. Later, before the Roman official, she identifies herself as a Christian. The account holds both moments together. Perpetua’s first-person section ends before the arena. Another voice tells what happens there.",
    bodyBasis: "historical-evidence", review,
    sources: [{ ...passion, locator: "The Passion §§3, 6, 10, 18–21" }],
    encounterPath: "/human-story/perpetua/",
    related: ["mothers-kiss", "what-survives"],
  },
  {
    slug: "jonah-beneath-the-vine", category: "art", title: "Jonah beneath the vine",
    body: "A man reclines beneath broad marble leaves. An unknown sculptor working around 280–290 CE chose the moment when Jonah still has shade. The early Christian sculpture gives that shelter a shape. In Jonah 4 the plant withers, and a question about Nineveh outlasts it.",
    bodyBasis: "artistic-reception", review,
    sources: [{
      id: "cma-jonah", title: jonahMedia.title, url: jonahMedia.sourceRecordUrl,
      locator: "Cleveland Museum of Art, accession 1965.239, object description and date",
      kind: "reception", edition: "Cleveland Museum of Art collection record", checkedAt: "2026-10-11",
      rights: jonahMedia.rightsStatement, limits: jonahMedia.historicalFit,
    }, jonahSource],
    media: jonahMedia, encounterPath: "/jonah/",
    related: ["jonah-4-and-mercy", "lachish-relief"],
  },
  {
    slug: "psalm-8-3-4", category: "scripture", title: "Psalm 8:3–4",
    body: "The writer of Psalm 8 looks toward the heavens and asks what man is. The moon and the stars make the scale of the question felt. Yet the question turns on something more intimate. Why does the God who set them in place take notice of us?",
    bodyBasis: "editorial-reflection", review,
    ...bsb("PSA/8", "Psalm 8:3–4", "The lines are a question addressed to God in a poem. The reflection follows the movement from the heavens to God’s attention to human beings.", [
      { number: 3, text: "When I behold Your heavens,\nthe work of Your fingers,\nthe moon and the stars,\nwhich You have set in place —" },
      { number: 4, text: "what is man that You are mindful of him,\nor the son of man that You care for him?" },
    ]),
    related: ["genesis-1-1", "what-survives"],
  },
  {
    slug: "what-survives", category: "reflection", title: "What survives of a human life?",
    body: "Perpetua’s account remembers nursing her son in prison. In a letter to Trajan, Pliny mentions two enslaved women he had tortured. He leaves both unnamed. How much of what we know about the past depends on who was able to write, and whose words someone thought worth keeping?",
    bodyBasis: "editorial-reflection", review,
    sources: [{ ...passion, locator: "The Passion §§2–3" }, { ...pliny, locator: "Letters 10.96.8–9" }],
    related: ["perpetua", "pliny-and-the-early-christians"],
  },
  {
    slug: "james-brother-of-jesus", category: "witness", title: "James, the brother of Jesus",
    body: "Paul remembers meeting James in Jerusalem and identifies him as the Lord’s brother. In a separate letter, Paul names James among those to whom the risen Jesus appeared. In the received text of Josephus, James appears in an account of a high priest convening judges and handing James and others over to be stoned. Each writer tells us something different about the same man.",
    bodyBasis: "historical-evidence", review,
    sources: [
      required(JAMES_SOURCES, "james-galatians-one"),
      required(JAMES_SOURCES, "james-corinthians"),
      required(JAMES_SOURCES, "james-josephus"),
    ],
    encounterPath: "/human-story/james/",
    related: ["perpetua", "what-survives"],
  },
  {
    slug: "mothers-kiss", category: "art", title: "Mary Cassatt’s Mother’s Kiss",
    body: "Mary Cassatt bends the composition around two faces. A mother leans in, holding her child close. The print dates to 1890–1891, many centuries after Perpetua’s imprisonment. Set beside the account of her nursing her son, it gives us a familiar gesture through which to approach a detail the ancient text preserves.",
    bodyBasis: "artistic-reception", review,
    sources: [{
      id: "nga-mothers-kiss", title: cassattMedia.title, url: cassattMedia.sourceRecordUrl,
      locator: "National Gallery of Art, accession 1943.3.2759, image and artwork overview",
      kind: "reception", edition: "National Gallery of Art collection record", checkedAt: cassatt.checkedAt,
      rights: cassattMedia.rightsStatement, limits: cassattMedia.historicalFit,
    }, { ...passion, locator: "The Passion §3" }],
    media: cassattMedia, encounterPath: "/human-story/perpetua/",
    related: ["perpetua", "what-survives"],
  },
  {
    slug: "mark-8-36", category: "scripture", title: "Mark 8:36",
    body: "Jesus calls the crowd and his disciples together before he asks what it would profit someone to gain the whole world. The question sounds like a reckoning. In the words just before it, Jesus has already spoken about taking up a cross and following him.",
    bodyBasis: "editorial-reflection", review,
    ...bsb("MRK/8", "Mark 8:34–36", "Jesus addresses the crowd with his disciples. The quotation is verse 36. The preceding verses supply the context of discipleship.", [
      { number: 36, text: "What does it profit a man to gain the whole world, yet forfeit his soul?" },
    ]),
    related: ["psalm-90-12", "james-brother-of-jesus"],
  },
  {
    slug: "pliny-and-the-early-christians", category: "witness", title: "Pliny and the early Christians",
    body: "The Roman governor Pliny asks Emperor Trajan how to deal with people accused of being Christians. He passes on an account of people gathering before dawn to sing to Christ as divine. He also reports torturing two enslaved women. The letter gives us the governor’s questions and his account of the investigation. The women’s own words never appear.",
    bodyBasis: "historical-evidence", review,
    sources: [{ ...pliny, locator: "Letters 10.96.1–2, 7–9" }],
    encounterPath: "/human-story/pliny/",
    related: ["what-survives", "james-brother-of-jesus"],
  },
  {
    slug: "lachish-relief", category: "art", title: "The Lachish relief",
    body: "In a relief from Sennacherib’s palace at Nineveh, siege engines climb ramps toward the walls of Lachish. The panel depicts the Assyrian assault of 701 BCE from the court that commissioned it. The ramps and engines receive careful attention. The people behind the walls reach us through an image made for the king who took their city.",
    bodyBasis: "historical-evidence", review,
    sources: [{
      id: reliefRecord.id, title: reliefRecord.title, url: reliefRecord.url,
      locator: reliefRecord.locator, kind: "artifact", edition: reliefRecord.institution,
      checkedAt: lachishSources.checkedAt, rights: reliefRecord.rights, limits: reliefRecord.limits,
    }],
    media: lachishRelief, encounterPath: "/lachish/",
    related: ["jonah-beneath-the-vine", "what-survives"],
  },
  {
    slug: "psalm-90-12", category: "scripture", title: "Psalm 90:12",
    body: "A day is small enough to count. Psalm 90 puts numbered human days beside the life of God, who is there before the mountains. When the psalm asks God to teach us to count our days, it names wisdom as the reason.",
    bodyBasis: "editorial-reflection", review,
    ...bsb("PSA/90", "Psalm 90:2–12", "The quotation is the petition in verse 12. Earlier verses set human time beside God’s eternity.", [
      { number: 12, text: "So teach us to number our days,\nthat we may present a heart of wisdom." },
    ]),
    related: ["psalm-8-3-4", "mark-8-36"],
  },
  {
    slug: "jonah-4-and-mercy", category: "reflection", title: "Jonah 4 and mercy",
    body: "A plant shelters Jonah and then withers. God puts Jonah’s concern for that one plant beside his own concern for Nineveh. Even the city’s animals enter the question. The book ends there, with the Lord still speaking and no reply from Jonah.",
    bodyBasis: "editorial-reflection", review,
    sources: [jonahSource],
    scripture: { book: "JON", chapter: 4, firstVerse: 6, lastVerse: 11, translationId: "WEB-engwebp", sourceId: jonahSource.id },
    encounterPath: "/jonah/",
    related: ["jonah-beneath-the-vine"],
  },
];
