def Peak (cells : List Nat) (index count total : Nat) (tied : Bool) : Prop :=
  cells.length = 16 ∧
  cells[index]? = some count ∧
  cells.all (fun n => n ≤ count) = true ∧
  cells.sum = total ∧
  decide (cells.count count > 1) = tied

-- Tenths of a percent, rounded to nearest with exact halves rounded up.
-- Check the interval directly so that the proof does not repeat Python's division.
def Share (count total tenths : Nat) (majority : Bool) : Prop :=
  0 < total ∧ count ≤ total ∧
  2 * tenths * total ≤ 2000 * count + total ∧
  2000 * count + total < 2 * (tenths + 1) * total ∧
  decide (2 * count > total) = majority
