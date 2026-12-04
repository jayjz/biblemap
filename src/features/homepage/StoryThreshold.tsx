import Link from "next/link";
import chapter from "@/content/scripture/web-jonah-4.json";
import { HOME_INTRO, HOME_THRESHOLD } from "@/content/home-editorial";
import { HOME_MEDIA } from "@/content/home-media";
import { ArchiveImage } from "./ArchiveImage";
import { Arrow } from "./Invitation";
import styles from "./threshold.module.css";

const verseText = (() => {
  const verse = chapter.verses.find(item => item.number === 4);
  if (!verse) throw new Error("The homepage needs the pinned text of Jonah 4:4.");
  return verse.text;
})();
const art = HOME_MEDIA.jonah;

export function StoryThreshold() {
  return (
    <div className={styles.threshold}>
      <section className={styles.opening} aria-labelledby="archive-title">
        <div className={styles.story}>
          <h1 id="archive-title">{HOME_INTRO.title}</h1>
          <h2><span>{HOME_THRESHOLD.premise}</span>{" "}{HOME_THRESHOLD.question}</h2>
          <p className={styles.deck}>{HOME_THRESHOLD.situation}</p>
          <div className={styles.actions}>
            <Link prefetch={false} href={HOME_THRESHOLD.passage} className={styles.primary}>
              Step into Jonah 4 <Arrow />
            </Link>
            <a href="#encounters" className={styles.secondary}>Find another story</a>
          </div>
          <p className={styles.purpose}>{HOME_INTRO.description}</p>
        </div>
        <figure className={styles.object} id="opening-art" tabIndex={-1} data-home-art="jonah">
          <ArchiveImage src={art.localPath} alt={art.altText} width={art.width} height={art.height} priority />
          <figcaption>
            <div>
              <p className={styles.objectType}>Later Christian art · {art.creationDate}</p>
              <p>{art.title}</p>
            </div>
            <details>
              <summary>Artwork &amp; provenance</summary>
              <p>{art.creator}. {art.historicalFit}</p>
              <p>{art.requiredAttribution}</p>
              <a href={art.sourceRecordUrl}>Source record &amp; rights</a>
            </details>
          </figcaption>
        </figure>
      </section>
      <section className={styles.trace} aria-labelledby="opening-trace-title">
        <div className={styles.excerpt}>
          <h2 id="opening-trace-title">In the text</h2>
          <blockquote cite={chapter.sourceUrl}>{verseText}</blockquote>
          <a href={chapter.sourceUrl}>Jonah 4:4 · World English Bible · Public domain</a>
        </div>
        <div className={styles.context}>
          <h2>On the map</h2>
          <p>{HOME_THRESHOLD.placePrompt}</p>
          <Link prefetch={false} href={HOME_THRESHOLD.place}>Find Nineveh in the atlas <Arrow /></Link>
        </div>
      </section>
    </div>
  );
}
