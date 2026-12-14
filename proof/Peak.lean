def Peak (cells : List Nat) (index count total : Nat) (tied : Bool) : Prop :=
  cells.length = 16 ∧
  cells[index]? = some count ∧
  cells.all (fun n => n ≤ count) = true ∧
  cells.sum = total ∧
  decide (cells.count count > 1) = tied
