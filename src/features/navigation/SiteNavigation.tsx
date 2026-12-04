"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useId, useRef } from "react";
import { SITE_ROUTE_GROUPS } from "./site-routes";
import styles from "./site-navigation.module.css";

function ListMark() {
  return <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
    <path d="M2 4h12M2 8h12M2 12h8" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
  </svg>;
}

export function SiteRouteMenu({ label = "All routes" }: { label?: string }) {
  const disclosure = useRef<HTMLDetailsElement>(null);
  const trigger = useRef<HTMLElement>(null);
  const panelId = useId();
  const pathname = usePathname();
  const activeRoute = pathname?.endsWith("/") ? pathname : `${pathname ?? ""}/`;

  useEffect(() => {
    function closeOnOutsidePress(event: PointerEvent) {
      const details = disclosure.current;
      if (details?.open && event.target instanceof Node && !details.contains(event.target)) details.open = false;
    }
    document.addEventListener("pointerdown", closeOnOutsidePress);
    return () => document.removeEventListener("pointerdown", closeOnOutsidePress);
  }, []);

  return <details ref={disclosure} className={styles.menu} data-site-route-menu="" onKeyDown={event => {
    if (event.key !== "Escape" || !event.currentTarget.open) return;
    event.preventDefault();
    event.stopPropagation();
    event.currentTarget.open = false;
    trigger.current?.focus();
  }}>
    <summary ref={trigger} aria-controls={panelId}><ListMark />{label}</summary>
    <nav id={panelId} className={styles.panel} aria-label="BibleMap routes">
      <p className={styles.panelIntro}>Choose what you want to explore</p>
      <div className={styles.groups}>
        {SITE_ROUTE_GROUPS.map(group => <section key={group.name} aria-label={group.name}>
          <p className={styles.groupTitle}>{group.name}</p>
          <ul>{group.links.map(({ href, title, cue }) => <li key={href}>
            {/* Real document links also leave the legacy root correctly after an in-place hash journey. */}
            <a href={href} aria-current={activeRoute === href ? "page" : undefined} onClick={() => {
              if (disclosure.current) disclosure.current.open = false;
            }}>
              <strong>{title}</strong><span>{cue}</span>
            </a>
          </li>)}</ul>
        </section>)}
      </div>
    </nav>
  </details>;
}

export function HomeNavigation() {
  return <header className={styles.home} data-biblemap-header="">
    <Link prefetch={false} href="/" className={styles.brand} aria-label="BibleMap: The human story">
      BibleMap<span>Scripture · lives · places</span>
    </Link>
    <nav className={styles.quick} aria-label="Main navigation">
      <Link prefetch={false} href="/human-story/worlds/stories/">Bible stories</Link>
      <a href="#encounters">People &amp; lives</a>
      <Link prefetch={false} href="/explore/">Atlas</Link>
    </nav>
    <SiteRouteMenu />
  </header>;
}
