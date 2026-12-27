import { orion } from "./orion.ts";
import { altair } from "./altair.ts";
import { spica } from "./spica.ts";
import { lark } from "./lark.ts";
import { pace } from "./pace.ts";
import { dorian } from "./dorian.ts";
import { halide } from "./halide.ts";
import { lucida } from "./lucida.ts";
import { sepia } from "./sepia.ts";
import { argent } from "./argent.ts";
import { tamarack } from "./tamarack.ts";
import { mistral } from "./mistral.ts";
import { cirrus } from "./cirrus.ts";
import { boreal } from "./boreal.ts";
import { solstice } from "./solstice.ts";
import { reef } from "./reef.ts";
import { mako } from "./mako.ts";
import { shoal } from "./shoal.ts";
import { kelp } from "./kelp.ts";
import { tide } from "./tide.ts";
import { iota } from "./iota.ts";
import { spar } from "./spar.ts";
import { joule } from "./joule.ts";
import { lode } from "./lode.ts";
import { zinnia } from "./zinnia.ts";
import { sloe } from "./sloe.ts";
import { hopfen } from "./hopfen.ts";
import { sorbet } from "./sorbet.ts";
import { calyx } from "./calyx.ts";
import { lupin } from "./lupin.ts";
import { haze } from "./haze.ts";
import { balsa } from "./balsa.ts";
import { calder } from "./calder.ts";
import { violet } from "./violet.ts";
import { fjord } from "./fjord.ts";
import { pennant } from "./pennant.ts";
import { cicada } from "./cicada.ts";
import { koa } from "./koa.ts";
import { marlin } from "./marlin.ts";
import { keel } from "./keel.ts";
import { elver } from "./elver.ts";
import { cobalt } from "./cobalt.ts";
import { barlow } from "./barlow.ts";
import { ember } from "./ember.ts";
import { basil } from "./basil.ts";
import { rosin } from "./rosin.ts";
import { quill } from "./quill.ts";
import { marten } from "./marten.ts";
import { whittle } from "./whittle.ts";
import { ginkgo } from "./ginkgo.ts";
import { nimbus } from "./nimbus.ts";
import { sorrel } from "./sorrel.ts";
import { cress } from "./cress.ts";
import { lagoon } from "./lagoon.ts";
import { estuary } from "./estuary.ts";
import { linnet } from "./linnet.ts";
import { largo } from "./largo.ts";
import { clover } from "./clover.ts";
import { dulce } from "./dulce.ts";
import { chirp } from "./chirp.ts";
import { russet } from "./russet.ts";
import { tangelo } from "./tangelo.ts";
import { otter } from "./otter.ts";
import { tundra } from "./tundra.ts";
import { sirocco } from "./sirocco.ts";
import { rally } from "./rally.ts";
import { mavis } from "./mavis.ts";
import { sienna } from "./sienna.ts";
import { secant } from "./secant.ts";
import { vellum } from "./vellum.ts";
import { vireo } from "./vireo.ts";
import { selvedge } from "./selvedge.ts";
import { larch } from "./larch.ts";
import { ducat } from "./ducat.ts";
import { turner } from "./turner.ts";
import { swift } from "./swift.ts";
import { fresno } from "./fresno.ts";
import { flicker } from "./flicker.ts";
import { sencha } from "./sencha.ts";
import { milpa } from "./milpa.ts";
import { ibis } from "./ibis.ts";
import { cinder } from "./cinder.ts";
import { lyra } from "./lyra.ts";
import { puff } from "./puff.ts";
import { plover } from "./plover.ts";
import { badger } from "./badger.ts";
import { mica } from "./mica.ts";
import { aspen } from "./aspen.ts";
import { cove } from "./cove.ts";
import { brook } from "./brook.ts";
import { mallow } from "./mallow.ts";
import { pinion } from "./pinion.ts";
import { tern } from "./tern.ts";
import { gale } from "./gale.ts";
import type { Instrument } from "./types.ts";

export const instruments = [
  orion,
  altair,
  spica,
  lark,
  pace,
  dorian,
  halide,
  lucida,
  sepia,
  argent,
  tamarack,
  mistral,
  cirrus,
  boreal,
  solstice,
  reef,
  mako,
  shoal,
  kelp,
  tide,
  iota,
  spar,
  joule,
  lode,
  zinnia,
  sloe,
  hopfen,
  sorbet,
  calyx,
  lupin,
  haze,
  balsa,
  calder,
  violet,
  fjord,
  pennant,
  cicada,
  koa,
  marlin,
  keel,
  elver,
  cobalt,
  barlow,
  ember,
  basil,
  rosin,
  quill,
  marten,
  whittle,
  ginkgo,
  nimbus,
  sorrel,
  cress,
  lagoon,
  estuary,
  linnet,
  largo,
  clover,
  dulce,
  chirp,
  russet,
  tangelo,
  otter,
  tundra,
  sirocco,
  rally,
  mavis,
  sienna,
  secant,
  vellum,
  vireo,
  selvedge,
  larch,
  ducat,
  turner,
  swift,
  fresno,
  flicker,
  sencha,
  milpa,
  ibis,
  cinder,
  lyra,
  puff,
  plover,
  aspen,
  mica,
  badger,
  gale,
  tern,
  pinion,
  mallow,
  brook,
  cove,
];
export type InstrumentKind = (typeof instruments)[number]["kind"];
const index = new Map<string, Instrument>(instruments.map((i) => [i.id, i]));
if (index.size !== instruments.length) throw Error("Duplicate instrument");
export const instrumentFor = (id: string) => index.get(id);
