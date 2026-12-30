# Evidence And Verification Limits

## How To Use The Knowledge

Official documentation links and scoped observations belong with their topic
guidance. Documentation establishes a documented contract, not universal native
compatibility. Source checks, mocked tests, native compilation, live readback,
convergence and save/reopen are separate evidence levels. Follow
[policy](ASSISTANT_POLICY.md) when planning verification.

## Material Limits

- [PGM guidance](01_PGM_Language.md) and [worked examples](08_PGM_Worked_Examples.md)
  are not universally compiled fixtures. Check unfamiliar syntax against the
  target build and retain source-only limitations when native testing is absent.
- [Native automation](07_COM_Automation.md) has scoped observations, not a certified
  multi-instance/lifecycle API. Existing-instance COM attachment can fail; sender
  exit status alone is not proof of script failure or success. Verify identity
  and fresh outputs. The bundled runner remains attach-only.
- [Dynamic guidance](11_Dynamic_Simulation.md) distinguishes actual time/steps,
  counter resets and inventory from input recovery. Observed overshoot is not a
  fixed correction; matching inventories after reopen does not prove a warm restart.
- [Graphics guidance](../../skills/syscad-graphics-editing/SKILL.md) retains the
  observed font conversion, handle renumbering, activation and dialog limits.
  Two-sheet disposable trials do not certify arbitrary batch edits, associated
  unit/custom-link graphics, exact font preservation or production models.
- [Saved inspection](14_AI_Project_Inspection.md) uses internal schemas, not a
  stable vendor API. A saved snapshot is not evidence of current unsaved values.
- [Reports](12_Excel_Archive_Reports.md) require template-specific verification;
  report completion does not prove all tags resolved or engineering acceptance.

## Package Checks

Maintainer tests use synthetic files and mocked native operations. The MCP test
may exercise a local stdio handshake without contacting SysCAD. Copy/link tests
do not certify automatic skill selection in a fresh Copilot session. No package
test grants live authority or proves licences, native APIs or plant acceptance.
Historical experiment records are not a portable standing authorisation.