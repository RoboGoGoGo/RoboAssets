import { cove } from "./cove.ts";
import { brook } from "./brook.ts";
import { mallow } from "./mallow.ts";
import { pinion } from "./pinion.ts";
import { tern } from "./tern.ts";
import { gale } from "./gale.ts";
import type { Instrument } from "./types.ts";

export const instruments = [gale, tern, pinion, mallow, brook, cove];
export type InstrumentKind = (typeof instruments)[number]["kind"];
const index = new Map<string, Instrument>(instruments.map((i) => [i.id, i]));
if (index.size !== instruments.length) throw Error("Duplicate instrument");
export const instrumentFor = (id: string) => index.get(id);
