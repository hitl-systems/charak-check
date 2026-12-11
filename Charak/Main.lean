import Lean.Data.Json
import Charak.Band

/-!
`lake exe charak <tables.json>` runs the band checks on every table and prints the faults as JSON.
Python only groups records into tables; finding and proving use the same Lean functions.
-/
open Lean Charak

structure BandJ where
  lo : Option Nat
  loClosed : Bool
  hi : Option Nat
  hiClosed : Bool
  deriving FromJson

structure TableJ where
  id : String
  bands : List BandJ
  deriving FromJson

def check (t : TableJ) : List Json :=
  let bands := t.bands.map fun b => ({ lo := b.lo, loClosed := b.loClosed, hi := b.hi, hiClosed := b.hiClosed } : Band)
  (overlaps bands).map (fun (i, j, w) => Json.mkObj [("table", t.id), ("kind", "overlap"), ("i", i), ("j", j), ("w", w)]) ++
  (gaps bands).map (fun (i, w) => Json.mkObj [("table", t.id), ("kind", "gap"), ("i", i), ("w", w)])

def main (args : List String) : IO UInt32 := do
  let some path := args.head? | IO.eprintln "usage: charak <tables.json>"; return 2
  let tables ← IO.ofExcept <| (Json.parse (← IO.FS.readFile path)) >>= fromJson? (α := List TableJ)
  IO.println (Json.arr (tables.flatMap check).toArray).compress
  return 0
