/** Visitor destinations, not a URL dump. The browser contract checks them against publication scope. */
export const SITE_ROUTE_GROUPS = [
  { name: "Scripture & encounters", links: [
    { href: "/jonah/", title: "Jonah", cue: "Read all four chapters, from the call to God's final question." },
    { href: "/human-story/thomas/", title: "Thomas", cue: "Read John’s account of the disciple who missed the encounter." },
    { href: "/human-story/perpetua/", title: "Perpetua & Felicity", cue: "Follow a mother and child through a prison account from Carthage." },
    { href: "/human-story/romanus/", title: "Romanus", cue: "Read two surviving accounts of a man who spoke under pressure." },
    { href: "/human-story/james/", title: "James", cue: "Follow the brother of Jesus through surviving accounts." },
  ] },
  { name: "Places & surviving evidence", links: [
    { href: "/explore/", title: "Biblical atlas", cue: "Locate cities and trace journeys on an interactive map." },
    { href: "/nineveh/", title: "Nineveh", cue: "Set Jonah’s story beside an ancient city and the objects that remain." },
    { href: "/lachish/", title: "Lachish", cue: "See what Scripture, Assyrian reliefs, and archaeology each tell us about the siege." },
    { href: "/human-story/pliny/", title: "Pliny", cue: "Read a Roman governor’s letters on loss and accusations against Christians." },
  ] },
  { name: "Art & reading paths", links: [
    { href: "/human-story/jonah-in-marble/", title: "Jonah in marble", cue: "See how a later Christian sculptor pictured Jonah at rest." },
    { href: "/human-story/genesis-in-paint/", title: "Genesis in paint", cue: "Look at Michelangelo’s ceiling, then return to Genesis." },
    { href: "/human-story/paths/a-name-under-pressure/", title: "A name under pressure", cue: "Read Gospel testimony beside Roman accounts and a prison narrative." },
    { href: "/human-story/paths/a-word-crosses-centuries/", title: "A word crosses centuries", cue: "Follow Jonah’s plant through translation and art." },
    { href: "/human-story/#discover", title: "Browse the archive", cue: "Find a person, a passage, or a place and see what it connects to." },
  ] },
] as const;
