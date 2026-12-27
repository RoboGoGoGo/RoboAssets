import plans from "../data/kitchen-plans.json" with { type: "json" };
import {
  itemTitle,
  normalize,
  pageSize,
  type Item,
  type Route,
} from "./catalog.ts";
import { galleryKeys, kitchenLabel } from "./kitchen.ts";

// Keep multiword model names together so a waffle and a cast iron skillet
// cannot accidentally match a search for a waffle iron.
const modelNames = new Set(
  plans.flatMap(({ objects }) => objects.split(" ").map(normalize)),
);
function searchTerms(query: string) {
  const words = normalize(query).split(" ").filter(Boolean);
  const terms: string[] = [];
  for (let start = 0; start < words.length;) {
    let end = Math.min(start + 8, words.length);
    while (
      end > start + 1 &&
      !modelNames.has(words.slice(start, end).join(" "))
    )
      end--;
    terms.push(words.slice(start, end).join(" "));
    start = end;
  }
  return terms;
}

const kitchens = plans.map(
  ({ template, size, width, depth, objects, seed }, preview) => {
    const title =
      template === "l_island"
        ? "L-shaped kitchen with island"
        : kitchenLabel(template) + " kitchen";
    return {
      kind: "kitchen" as const,
      seed,
      preview,
      template,
      title,
      size,
      width,
      depth,
      search: normalize(
        [
          title,
          template,
          size,
          objects,
          objects.includes("bar_top") ? "island breakfast bar" : "",
          objects.includes("larder") ? "pantry" : "",
          objects.includes("spindle_chair") ? "dining" : "",
          "kitchen plans layouts US Canada mobile robot",
        ].join(" "),
      ),
    };
  },
);
export type KitchenCard = (typeof kitchens)[number];

export function environmentCards(rooms: Item[], route: Route) {
  const words = searchTerms(route.q ?? "");
  const matches = kitchens.filter((plan) =>
    words.every((word) => plan.search.includes(word)),
  );
  const cards: (Item | KitchenCard)[] = [...rooms];
  // Feature one size per template before showing the remaining sizes. Keep
  // the existing second batch of fixed rooms accessible from page three.
  const families = new Map<string, KitchenCard[]>();
  for (const card of matches) {
    const sizes = families.get(card.template) ?? [];
    sizes.push(card);
    families.set(card.template, sizes);
  }
  // Rotate the selected size so the first gallery page also shows larger rooms.
  const featured = Array.from(
    families.values(),
    (sizes, i) => sizes[i % sizes.length],
  );
  const more = matches.filter((card) => !featured.includes(card));
  if (words.length) cards.push(...featured, ...more);
  else {
    cards.splice(pageSize, 0, ...featured.slice(0, pageSize));
    cards.push(...featured.slice(pageSize), ...more);
  }
  const { sort } = route;
  if (sort === "name") {
    const title = (card: Item | KitchenCard) =>
      card.kind === "kitchen" ? card.title : itemTitle(card);
    const collator = new Intl.Collator("en", { numeric: true });
    cards.sort((a, b) => collator.compare(title(a), title(b)));
  } else if (sort === "small" || sort === "large") {
    const width = (card: Item | KitchenCard) =>
      card.kind === "kitchen" ? card.width : card.size[0];
    cards.sort((a, b) => (width(a) - width(b)) * (sort === "small" ? 1 : -1));
  }
  return cards;
}

export function designerLink(route: Route, seed?: number) {
  const query = new URLSearchParams();
  if (seed !== undefined) query.set("seed", String(seed));
  for (const key of galleryKeys) {
    if (route[key]) query.set(key, String(route[key]));
  }
  return "/kitchens/" + (query.size ? "?" + query : "");
}
