# Building a grid

Josef Müller-Brockmann's method from *Grid Systems in Graphic Design* (Niggli, 1996). Page numbers refer to that book.

**Units.** He measures in Didot points and ciceros (1 cicero = 12 Didot pt = 4.51 mm). ArtCraft apps use PostScript points (1 pt = 1/72 in ≈ 0.353 mm). Copy his proportions and line counts, not his cicero figures.

## Method

1. **Analyse the job** (pp. 49, 54–57). Amount and kind of text, number of pictures and how many are large or small, captions or footnotes, format, printing method, reading distance. Decide whether margins only frame the content or have a visual job.
2. **Choose body size and leading.** This sets the **line pitch**. Example: 10/12 gives 12 pt. Body for a handout is usually 10–12 pt for staff, 12–14 pt for the public (see print.md).
3. **Set the measure.** About 7–10 words or 50–65 characters per line for body text (p. 30). The column width follows from the body size; a larger size needs a wider column. When a title sits over body text in the same column, size the column for the body.
4. **Choose columns** (p. 57). One column gives little freedom. Two suit text with pictures and split into 4. Three split into 6 but bring narrow lines and small type. Four suit much text, many pictures or statistics, and split into 8 and 16. Gutter: one or two line pitches, or a width that reads clearly as a gap at the body size.
5. **Derive the type area.** Page height minus margins, rounded down to a whole number of lines. Margins unequal, foot deepest (p. 41: head 1.5 : inner 1 : outer 2 : foot 3, generous for literature; tighten for flyers). For single sheets, inner and outer are left and right.
6. **Divide into fields** (pp. 58–62). Choose the field count, then solve `lines = fields × n + (fields − 1) × gap` with whole numbers. If it does not divide, reduce the type area until it does.
   - Worked example (pp. 58–59): 57 lines, 4 fields, 1-line gaps. 57 − 3 = 54; 54 ÷ 4 = 13.5, not whole. Use 13 lines per field: 4 × 13 + 3 = 55 lines. The type area becomes 55 lines.
   - Counts that divide well (p. 67): 53 lines = 9 × 5 + 8 or 6 × 8 + 5; 59 lines = 12 × 4 + 11, 10 × 5 + 9, 6 × 9 + 5, 5 × 11 + 4 or 4 × 14 + 3.
7. **Fit the type scale to the pitch** (pp. 59, 66, 87). Every style's pitch divides or multiplies the body pitch so that all of them meet regularly. On a 12 pt pitch: captions 6/6 (two lines = one body line) or 7/8 (three lines = two body lines), titles 20/24 (one line = two body lines). His own book: text 9/12, captions 7/8, titles 12 pt semibold, on A4 with 32 fields.
8. **Check and redo** (p. 60). Look at the type area against the page and margins at 1:1. If it is not satisfying, start again.

## Choosing the number of fields

| Fields | Suits | Notes |
| --- | --- | --- |
| 8 (2 × 4) | Flyers, leaflets, brochures | Eight picture sizes. Splits to 16 vertically. Restless without discipline (pp. 72, 75). |
| 20 (4 × 5) | Richer brochures, magazines | Many layout options; the challenge is variety page after page (p. 76). |
| 32 (4 × 8) | Catalogues with many items | Fine gradations of picture size; needs strong self-discipline (p. 87). |

Grids drawn in the book (A4): 8 fields with 2 columns of 19 cic and a 12 pt gutter; 20 fields with 4 columns; 32 fields with 4 columns of 9 cic. In each, field height plus gap is a whole number of 12-point lines (14, 11 and 7).

## Aligning to the fields

- The first text line sits at the top of a field and the last line stands on its bottom (p. 58).
- A picture's top aligns with the cap height of the first text line beside it, and its bottom with the descenders of the last line (pp. 59, 65). The visible field is therefore slightly shorter than its lines.
- Gaps between pictures are 1, 2 or 3 empty lines, never halves (p. 64). The same holds for gaps between a subtitle and its text (p. 106).
- The smallest picture is one field; every picture spans whole fields (p. 11).

## Pictures, tints and cut-outs

- Cut-out photos and free-form illustrations look unplaced. Anchor them with a tint or line border the size of a field, or with rules at the field's top and bottom (pp. 98–100). A closed geometric illustration takes the column width.
- **Text on a tint** (pp. 101–103): if the tint and the text share edges, the letters touch colour on three sides and white on the fourth. Either keep the tint to the field and indent the text a few points inside it, or extend the tint beyond the type area. Choose by which edge must align with neighbouring lines. Lighter tints read better. Often cleaner: print the emphasised text in colour instead of on a block.
- Butt pictures together only for one atmospheric whole (p. 69). Let pictures dominate the white space, or the page goes dull (p. 70).

## Series, covers and space

- Design the cover, panels or slide master on the same grid as the inside, so a series reads as one family (pp. 135–138).
- For posters, signs, slides and exhibitions, plan for the furthest distance the text must be read from and for eye level; close-reading text placed high tires the reader (pp. 142, 145).
