# Spec Template for Claude Code Execution

Use this template when writing specs for each task.

```markdown
# Spec: [Task ID] — [Task Title]

## Context
[Brief context on where this task fits in the overall plan.]

## Objective
[One sentence: what this spec accomplishes when done.]

## Files to Create/Modify
| File | Action | Purpose |
|------|--------|---------|
| `path/to/file.ts` | Create | [Why] |
| `path/to/other.ts` | Modify | [Why] |

## Detailed Implementation

### Step 1: [Description]
```language
// Exact code or pseudocode with function signatures
function functionName(param: Type): ReturnType {
  // Implementation notes
}
```

### Step 2: [Description]
[Continue with precise instructions...]

## Data Types & Interfaces
```language
// All types, interfaces, schemas this task introduces or modifies
interface Example {
  id: string;
  name: string;
  createdAt: Date;
}
```

## Dependencies
- [Task X] must be completed first because [reason]
- [Package Y] must be installed

## Done Criteria
- [ ] [Specific, testable criterion 1]
- [ ] [Specific, testable criterion 2]
- [ ] [Specific, testable criterion 3]
- [ ] All existing tests still pass
- [ ] No TypeScript/lint errors introduced

## Edge Cases & Error Handling
- [Edge case 1]: [How to handle]
- [Edge case 2]: [How to handle]
```
