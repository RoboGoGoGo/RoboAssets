import plans from "../data/kitchen-plans.json" with { type: "json" };
import {
  itemTitle,
  normalize,
  pageSize,
  type Item,
  type Route,
} from "./catalog.ts";
import { galleryKeys, kitchenLabel } from "./kitchen.ts";

const kitchens = plans.map(
  ({ template, size, width, depth, objects }, seed) => {
    const title =
      template === "l_island"
        ? "L-shaped kitchen with island"
        : kitchenLabel(template) + " kitchen";
    return {
      kind: "kitchen" as const,
      seed,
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
          "kitchen plans layouts US Canada mobile robot",
        ].join(" "),
      ),
    };
  },
);
export type KitchenCard = (typeof kitchens)[number];

export function environmentCards(rooms: Item[], route: Route) {
  const words = normalize(route.q ?? "")
    .split(" ")
    .filter(Boolean);
  const matches = kitchens.filter((plan) =>
    words.every((word) => plan.search.includes(word)),
  );
  const cards: (Item | KitchenCard)[] = [...rooms];
  // Keep the first page of featured rooms, followed by the complete plan collection.
  cards.splice(words.length ? rooms.length : pageSize, 0, ...matches);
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
