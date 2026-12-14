-- Coordinates are nonnegative integer offsets from the southwest corner.
abbrev Site := Nat × Nat × Nat

def band (x width : Nat) : Nat :=
  if 4*x < width then 0 else
  if 4*x < 2*width then 1 else
  if 4*x < 3*width then 2 else 3

-- Internal edges belong to the higher band. The upper endpoint stays in band 3.
def InBand (x width i : Nat) : Prop :=
  (i = 0 ∧ 4*x < width) ∨
  (i = 1 ∧ width ≤ 4*x ∧ 4*x < 2*width) ∨
  (i = 2 ∧ 2*width ≤ 4*x ∧ 4*x < 3*width) ∨
  (i = 3 ∧ 3*width ≤ 4*x ∧ x ≤ width)

theorem band_unique (x width i : Nat) (hw : 0 < width) (hx : x ≤ width) :
    InBand x width i ↔ i = band x width := by
  unfold InBand band
  repeat' split
  all_goals omega

def slot (w h : Nat) (p : Site) := 4 * band p.2.2 h + band p.2.1 w

theorem slot_bound (w h : Nat) (p : Site) : slot w h p < 16 := by
  unfold slot band
  repeat' split
  all_goals omega

def uniqueSites : List Site → List Site
  | [] => []
  | p :: ps => if p.1 ∈ ps.map Prod.fst then uniqueSites ps else p :: uniqueSites ps

theorem one_per_id (rows : List Site) (id : Nat) :
    ((uniqueSites rows).map Prod.fst).count id =
      if id ∈ rows.map Prod.fst then 1 else 0 := by
  induction rows with
  | nil => simp [uniqueSites]
  | cons p ps ih =>
    rw [List.map_cons (f := Prod.fst) (a := p)]
    by_cases eq : p.1 = id
    · subst id
      by_cases h : p.1 ∈ ps.map Prod.fst <;> simp [uniqueSites, h, ih]
    · by_cases h : p.1 ∈ ps.map Prod.fst <;>
        simp [uniqueSites, h, ih, eq, Ne.symm eq] <;> split <;> split <;> simp_all

def histogram (rows : List Site) (w h : Nat) : List Nat :=
  let slots := (uniqueSites rows).map (slot w h)
  (List.range 16).map fun i => slots.count i

def Spatial (rows : List Site) (w h : Nat) (cells : List Nat) (total : Nat) : Prop :=
  0 < w ∧ 0 < h ∧
  rows.all (fun p => p.2.1 ≤ w && p.2.2 ≤ h) = true ∧
  rows.any (fun p => p.2.1 == 0) = true ∧ rows.any (fun p => p.2.1 == w) = true ∧
  rows.any (fun p => p.2.2 == 0) = true ∧ rows.any (fun p => p.2.2 == h) = true ∧
  rows.all (fun p => rows.all (fun q => p.1 != q.1 || p.2 == q.2)) = true ∧
  (uniqueSites rows).length = total ∧ histogram rows w h = cells

private theorem add_one (x : Nat) (xs bins : List Nat) :
    (bins.map fun i => (x :: xs).count i).sum =
    (bins.map fun i => xs.count i).sum + bins.count x := by
  induction bins with
  | nil => simp
  | cons b bs ih =>
    simp only [List.map_cons, List.sum_cons]
    rw [ih, List.count_cons, List.count_cons (a := x) (b := b)]
    have same : (x == b) = (b == x) := by
      apply Bool.eq_iff_iff.mpr
      rw [beq_iff_eq, beq_iff_eq, eq_comm]
    rw [same]
    omega

theorem conserved (rows : List Site) (w h : Nat) :
    (histogram rows w h).sum = (uniqueSites rows).length := by
  unfold histogram
  generalize uniqueSites rows = sites
  induction sites with
  | nil =>
    simp only [List.map_nil]
    decide
  | cons p ps ih =>
    simp only [List.map_cons, add_one, List.count_range, ite_eq_left (slot_bound w h p),
      List.length_cons, ih]
