/-!
# Text as a number

A page's UTF-8 bytes, read in base 256 with the last byte lowest, are one natural number. Lean's kernel does
arithmetic on natural numbers of any size, so checking a quotation is one division, one remainder and one comparison
(the idea is Leanvidhan's `Text.lean`).

`occurs page quote len k` says: the `len` bytes of `quote` sit in `page` with `k` bytes after them.
`occurs_iff` proves that this arithmetic means exactly that, byte by byte.
-/
namespace Charak

/-- Byte `i` of `x`, counting from the end (byte 0 is the last). -/
def digit (x i : Nat) : Nat := x / 256 ^ i % 256

/-- The `len` bytes of `quote` are in `page`, followed by `k` more bytes. -/
def occurs (page quote len k : Nat) : Prop := page / 256 ^ k % 256 ^ len = quote

instance (page quote len k : Nat) : Decidable (occurs page quote len k) :=
  inferInstanceAs (Decidable (_ = _))

theorem digit_div (x k i : Nat) : digit (x / 256 ^ k) i = digit x (k + i) := by
  simp only [digit, Nat.div_div_eq_div_mul, Nat.pow_add]

theorem digit_mod {x len i : Nat} (h : i < len) : digit (x % 256 ^ len) i = digit x i := by
  unfold digit
  have hl : 256 ^ len = 256 ^ i * (256 * 256 ^ (len - i - 1)) := by
    rw [← Nat.pow_succ', ← Nat.pow_add]; congr 1; omega
  rw [hl, Nat.mod_mul_right_div_self, Nat.mod_mul_right_mod]

/-- Two numbers below `256 ^ n` are equal when their `n` bytes are. -/
theorem eq_of_digits : ∀ {n a b : Nat}, a < 256 ^ n → b < 256 ^ n →
    (∀ i, i < n → digit a i = digit b i) → a = b
  | 0, a, b, ha, hb, _ => by simp at ha hb; omega
  | n + 1, a, b, ha, hb, h => by
    have h0 : a % 256 = b % 256 := by simpa [digit] using h 0 (by omega)
    have hdiv : a / 256 = b / 256 := by
      apply eq_of_digits (n := n)
      · rw [Nat.div_lt_iff_lt_mul (by decide)]; rwa [← Nat.pow_succ]
      · rw [Nat.div_lt_iff_lt_mul (by decide)]; rwa [← Nat.pow_succ]
      · intro i hi
        have := h (i + 1) (by omega)
        simp only [digit, Nat.div_div_eq_div_mul, ← Nat.pow_succ'] at this ⊢
        exact this
    rw [← Nat.div_add_mod a 256, ← Nat.div_add_mod b 256, hdiv, h0]

/-- The check means what it says: byte `k + i` of the page is byte `i` of the quote, for every byte of the quote. -/
theorem occurs_iff {page quote len k : Nat} (hq : quote < 256 ^ len) :
    occurs page quote len k ↔ ∀ i, i < len → digit page (k + i) = digit quote i := by
  unfold occurs
  constructor
  · intro h i hi
    rw [← h, digit_mod hi, digit_div]
  · intro h
    apply eq_of_digits (Nat.mod_lt _ (Nat.pow_pos (by decide : 0 < 256))) hq
    intro i hi
    rw [digit_mod hi, digit_div]
    exact h i hi

end Charak
