/-!
# Weight bands

A band is an interval of whole grams, each end closed, open or absent ("≥ 75 kg" has no upper end). A dosing table is
a list of bands. Two faults are checked here, and the same functions both find them (`lake exe charak`) and prove
them (`decide` in `Findings.lean`):

* an overlap: one weight that two bands both claim;
* a gap: a weight between two bands that no band claims.
-/
namespace Charak

structure Band where
  lo : Option Nat
  loClosed : Bool
  hi : Option Nat
  hiClosed : Bool
  deriving Repr, DecidableEq, Inhabited

/-- Is weight `w` (grams) in the band? -/
def Band.mem (b : Band) (w : Nat) : Bool :=
  (match b.lo with
   | none => true
   | some l => if b.loClosed then l ≤ w else l < w) &&
  (match b.hi with
   | none => true
   | some h => if b.hiClosed then w ≤ h else w < h)

/-- The smallest weight the band could contain, if it has a lower end. -/
def Band.least (b : Band) : Nat :=
  match b.lo with
  | none => 0
  | some l => if b.loClosed then l else l + 1

/-- Weight `w` is in no band of the table. -/
def unclaimed (t : List Band) (w : Nat) : Bool := t.all fun b => !b.mem w

/-- Two bands of a table overlap at their larger least weight, if they overlap anywhere: the witness to prove. When
neither band has a lower end that weight would be 0 kg, so the last whole kilogram below both upper ends is used. -/
def overlapAt (a b : Band) : Option Nat :=
  let w := match a.lo, b.lo, a.hi, b.hi with
    | none, none, some x, some y => (min x y - 1) / 1000 * 1000
    | _, _, _, _ => max a.least b.least
  if a.mem w && b.mem w then some w else none

/-- Between `a` and the next band `b` (ordered by least weight), a weight neither claims, if any: a whole kilogram when
the stretch holds one (so the gap is real even when weights are rounded), else its middle. -/
def gapAt (t : List Band) (a b : Band) : Option Nat :=
  match a.hi with
  | none => none
  | some h =>
    let first := if a.hiClosed then h + 1 else h
    let last := b.least
    if first < last then
      let kg := (first + 999) / 1000 * 1000
      let w := if kg < last then kg else (first + last - 1) / 2
      if unclaimed t w then some w else none
    else none

/-- Every pair of bands that overlap, with the weight where they do. -/
def overlaps (t : List Band) : List (Nat × Nat × Nat) :=
  (List.range t.length).flatMap fun i =>
    (List.range t.length).filterMap fun j =>
      if i < j then (overlapAt t[i]! t[j]!).map fun w => (i, j, w) else none

/-- Every gap between consecutive bands (by least weight), with a weight in it that no band claims. -/
def gaps (t : List Band) : List (Nat × Nat) :=
  let order := (List.range t.length).mergeSort fun i j => t[i]!.least ≤ t[j]!.least
  (order.zip order.tail).filterMap fun (i, j) => (gapAt t t[i]! t[j]!).map fun w => (i, w)

end Charak
