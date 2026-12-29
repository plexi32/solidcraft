//! A fit point spline with tangent handles may leave one of its fit points without one: the slot
//! of that point in `handles` is `null`, and the curve bends smoothly through it. A spline with a
//! handle at every point, or with none, is saved as before, so older designs open unchanged and
//! need no migration step.
//!
//! The last release warns about the newer format number. It can't read a sketch whose spline has
//! such an empty slot, so it leaves that sketch out of the model, says so, and keeps it when the
//! design is saved there.
