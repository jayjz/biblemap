import { SiteRouteMenu } from "@/features/navigation/SiteNavigation";
import type { ReactNode } from "react";
import Link from "next/link";
import type { WorldId } from "@/domain/human-story";
import { WORLDS } from "./worlds";
import styles from "./human-story.module.css";

export function HumanStoryFrame({
  children,
  activeWorld,
  immersive = false,
  footer = true,
}: {
  children: ReactNode;
  activeWorld?: WorldId;
  immersive?: boolean;
  footer?: boolean;
}) {
  const worldNavigation = <nav aria-label="Explore the five worlds" className={styles.nav}>
    {WORLDS.map((world) => <Link prefetch={false} key={world.id} href={`/human-story/worlds/${world.id}/`} aria-current={activeWorld === world.id ? "page" : undefined}>{world.name}</Link>)}
  </nav>;
  return (
    <div className={`${styles.shell}${immersive ? ` ${styles.immersive}` : ""}`}>
      <a className={styles.skip} href="#main">
        Skip to content
      </a>
      <header className={styles.header} data-biblemap-header="">
        <Link
          prefetch={false}
          className={styles.wordmark}
          href="/"
          aria-label="BibleMap: The human story"
        >
          <svg
            width="27"
            height="30"
            viewBox="0 0 27 30"
            fill="none"
            aria-hidden="true"
          >
            <path
              d="M3 4v22M13 2v24M23 4v22M3 10c7-10 13 15 20 3M3 19c7-10 13 15 20 3"
              stroke="currentColor"
              strokeWidth="1.6"
            />
          </svg>
          <span>
            BibleMap<small>The human story</small>
          </span>
        </Link>
        {immersive ? <details className={styles.worldMenu}><summary>Explore BibleMap</summary>{worldNavigation}</details> : worldNavigation}
        <Link prefetch={false} className={styles.atlasLink} href="/explore/">
          Open Atlas <span aria-hidden="true">↗</span>
        </Link>
        <SiteRouteMenu />
      </header>
      <main id="main" tabIndex={-1}>
        {children}
      </main>
      {footer && <footer className={styles.footer}>
        <Link href="/nineveh/" prefetch={false}>
          Return to Nineveh
        </Link>
        <p>Scripture at the center. A world of connections.</p>
        <Link prefetch={false} href="/jonah/#jonah-1-calling">
          Read Jonah from the beginning
        </Link>
      </footer>}
    </div>
  );
}
