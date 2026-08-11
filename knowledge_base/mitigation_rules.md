# Mitigation Rules

## Scope Reduction Strategies
- Apply Brooks' Law: avoid adding more personnel to a late project. Instead, freeze team size and reduce scope.
- Aggressively cut non-core features (prioritize P0 over P1/P2).
- Deliver core value iteratively rather than attempting a big bang release.

## API Contract Stabilization
- Enforce strict OpenAPI specifications before development begins to avoid integration issues.
- Utilize mock servers to decouple frontend and backend development timelines.
- Establish robust API versioning early to handle inevitable breaking changes.

## Test Automation & Dependency Management
- Integrate CI/CD pipelines early to catch regressions in fast-moving projects.
- Freeze dependency versions to prevent unexpected breakages close to deadlines.
- Increase unit test coverage specifically on complex business logic components.
