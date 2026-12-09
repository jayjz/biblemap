import type { HumanSource } from "./human-story.ts";
import type { CuratedMediaAsset } from "./media.ts";
import type { Claim, Passage, Review } from "./story.ts";

export const SCROLL_CATEGORIES = ["scripture", "witness", "art", "reflection"] as const;
export const SCROLL_BODY_WORD_LIMIT = 90;

export type ScrollScriptureReference = Pick<Passage, "book" | "chapter" | "firstVerse" | "lastVerse" | "translationId" | "sourceId">;

export type ScrollScriptureQuotation = ScrollScriptureReference &
  Pick<Passage, "verses" | "retrievedAt" | "checksum" | "rightsStatement" | "rightsUrl">;

export type ScrollCardMedia = CuratedMediaAsset & { rightsUrl: string };

type ScrollCategory = (typeof SCROLL_CATEGORIES)[number];

interface ScrollCardBase {
  slug: string;
  title: string;
  body: string;
  bodyBasis: Exclude<Claim["basis"], "biblical-text"> | "artistic-reception" | "editorial-reflection";
  sources: readonly [HumanSource, ...HumanSource[]];
  media?: ScrollCardMedia;
  encounterPath?: `/${string}/`;
  review: Review;
  related: readonly [string] | readonly [string, string];
}

export type ScrollCard = ScrollCardBase & (
  | { category: "scripture"; scripture: ScrollScriptureQuotation }
  | { category: Exclude<ScrollCategory, "scripture">; scripture?: ScrollScriptureReference & { verses?: never } }
);
