/**
 * Centralized studio configuration & uploaded photograph archive.
 * Update `STUDIO_PROFILE` with the photographer's real name, biography, and contact links.
 * No awards, fake years of experience, or invented achievements are added here.
 */

export const STUDIO_PROFILE = {
  brandName: "Studio Archive",
  photographerName: "Lead Photographer",
  tagline: "Still frames crafted in natural light, quiet intimacy, and timeless color.",
  shortIntro:
    "Focused on honest wedding narratives, intimate couple portraits, and cultural celebrations — photographed with restraint so every silk fold, glance, and petal feels as vivid decades from now as the moment it happened.",
  biography: [
    "Every photograph in this archive begins with observation rather than staging. Light falling across a courtyard pillar, a quiet breath between ceremonies, hands meeting under tall pines — these unhurried moments carry the weight of a story.",
    "Working across weddings, pre-wedding portraits, and traditional ceremonies, the studio pairs editorial framing with natural color grading so garments, skin tones, and environments remain true to life.",
  ],
  stylePillars: [
    {
      index: "01",
      title: "Natural Light First",
      detail: "Shaping ambient daylight and soft evening shadows before reaching for artificial strobes.",
    },
    {
      index: "02",
      title: "Editorial Composition",
      detail: "Clean lines, layered depth, and generous framing that honor traditional textiles and spaces.",
    },
    {
      index: "03",
      title: "True-to-Moment Pacing",
      detail: "Unobtrusive direction that leaves room for candid laughter, glances, and family warmth.",
    },
  ],
  services: ["Wedding", "Portrait", "Events", "Editorial"],
  contact: {
    email: "studio@example.com",
    phone: "+91 00000 00000",
    location: "Available for Commissions Worldwide",
    instagramHandle: "@yourstudio",
    instagramUrl: "https://instagram.com/",
    whatsappUrl: "https://wa.me/",
  },
  // Replace these when ready with final real studio details (shown transparently on About/Contact).
  isPlaceholderProfile: true,
};

/**
 * All 7 actual photographs uploaded by the user.
 * Original natural aspect ratios are strictly preserved (`width` / `height`).
 */
export const PHOTO_ARCHIVE = [
  {
    id: "photo-01",
    src: "/photos/photo-01-royal-duo.jpg",
    title: "Quiet Poise",
    category: "Wedding",
    frameLabel: "FRAME 01",
    width: 736,
    height: 1104,
    aspectRatio: 736 / 1104,
    caption: "Back-to-back portrait against minimalist foliage in silk and ivory sherwani.",
    featured: true,
    // Organic editorial print placement for the flash-triggered intro stack (desktop viewport %)
    stack: { x: -24, y: -6, rotate: -7.5, scale: 0.92, z: 10 },
  },
  {
    id: "photo-02",
    src: "/photos/photo-02-pine-walk.jpg",
    title: "Beneath the Pines",
    category: "Portrait",
    frameLabel: "FRAME 02",
    width: 736,
    height: 1104,
    aspectRatio: 736 / 1104,
    caption: "An unhurried walk beneath soaring casuarina trees in blush pink.",
    featured: true,
    stack: { x: 26, y: -10, rotate: 6.2, scale: 0.88, z: 12 },
  },
  {
    id: "photo-03",
    src: "/photos/photo-03-kasavu-serenade.jpg",
    title: "Gold & Kasavu",
    category: "Portrait",
    frameLabel: "FRAME 03",
    width: 736,
    height: 872,
    aspectRatio: 736 / 872,
    caption: "Warm morning light touching ivory linen and traditional gold-bordered silk.",
    featured: true,
    stack: { x: -11, y: 12, rotate: 3.4, scale: 0.95, z: 14 },
  },
  {
    id: "photo-04",
    src: "/photos/photo-04-temple-promise.jpg",
    title: "Mandapam Vow",
    category: "Wedding",
    frameLabel: "FRAME 04",
    width: 736,
    height: 1057,
    aspectRatio: 736 / 1057,
    caption: "Crimson silk and candid laughter framed by heritage courtyard pillars.",
    featured: true,
    stack: { x: 14, y: 9, rotate: -4.8, scale: 0.96, z: 16 },
  },
  {
    id: "photo-05",
    src: "/photos/photo-05-forest-lotus.jpg",
    title: "Lotus Garland",
    category: "Wedding",
    frameLabel: "FRAME 05",
    width: 736,
    height: 1104,
    aspectRatio: 736 / 1104,
    caption: "A quiet forest embrace softened by magenta weaves and fresh pink lotuses.",
    featured: true,
    stack: { x: -29, y: 10, rotate: -10.5, scale: 0.84, z: 18 },
  },
  {
    id: "photo-06",
    src: "/photos/photo-06-lawn-embrace.jpg",
    title: "After the Garlands",
    category: "Events",
    frameLabel: "FRAME 06",
    width: 736,
    height: 920,
    aspectRatio: 736 / 920,
    caption: "Warm saffron and marigold garlands under a canopy of deep garden greens.",
    featured: false,
    stack: { x: 24, y: 14, rotate: 9.0, scale: 0.86, z: 20 },
  },
  {
    id: "photo-07",
    src: "/photos/photo-07-petal-shower.jpg",
    title: "Shower of Petals",
    category: "Editorial",
    frameLabel: "FRAME 07",
    width: 736,
    height: 872,
    aspectRatio: 736 / 872,
    caption: "Suspended pink petals catching bright backlight at the heart of the celebration.",
    featured: true,
    // Centerpiece hero print landing on top of the layered stack
    stack: { x: 0, y: -2, rotate: -1.2, scale: 1.08, z: 24 },
  },
];

export const CATEGORIES = [
  {
    name: "Wedding",
    subtitle: "Ceremonies, rituals & heirloom moments",
    cover: "/photos/photo-04-temple-promise.jpg",
  },
  {
    name: "Portrait",
    subtitle: "Intimate couple & natural-light studies",
    cover: "/photos/photo-03-kasavu-serenade.jpg",
  },
  {
    name: "Events",
    subtitle: "Gatherings, garlands & candid energy",
    cover: "/photos/photo-06-lawn-embrace.jpg",
  },
  {
    name: "Editorial",
    subtitle: "Framed movement, light & fine silk detail",
    cover: "/photos/photo-07-petal-shower.jpg",
  },
];
