# Model critique

Every batch of models is judged against its references before it goes into the game. Justin asked for this on 2026-12-19. Danny's agent makes the model and the sheet, and Claude writes the critique, so nobody judges only their own work.

## The sheet

Danny's agent puts one picture per batch in this folder, such as `docs/models/crawler-grades-1-4.jpg`, at most 500 KB:

- Each model from the front, the side and a three-quarter angle, and once as wireframe. Same scale and light for all of them, with a label.
- One row with every model as a flat black outline, at the size it has on screen from 250 and from 800 studs.
- For grades 7 and up, two or three moments of the effect.

The PR or the reply names the request and the references it was made from.

## The critique

Claude opens the sheet next to the reference pictures. Claude first writes down what makes the reference work, and only then looks at the model and the maker's notes. Each question gets `yes`, or `no` with the one change that would fix it:

1. **Outline:** can you name the type from the black outline alone, also next to its neighbors?
2. **Machine:** can you see what holds each joint, what pushes it and where it bolts on?
3. **Detail:** is it as rich as the reference, in three sizes with calm areas between, and not just boxes?
4. **Scale:** does it look like a piece of a 100-stud machine?
5. **Own character:** do its style, grade and effect set it apart from every other part?
6. **Our own design:** does it reach the quality of the reference without copying it?

- **It passes with six times yes.** A model that only needs taste, such as a nicer color, passes too.
- **At most three changes per round,** the most visible first. Each says what to change, where, and what in the reference shows it.
- **After three rounds without a pass,** stop. Show Justin the sheet next to the reference and ask one question.
- **The same `no` in two batches** is a new lesson in [LESSONS.md](../LESSONS.md).

## Results

| Date | Sheet | Round | Result |
| --- | --- | --- | --- |
