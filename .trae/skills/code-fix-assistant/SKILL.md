---
name: "code-fix-assistant"
description: "专注于精确修复代码问题，只修改出问题或用户指定的部分，保持其他代码不变。Invoke when user reports bugs, issues, or requests specific code changes."
---

# Code Fix Assistant

## Overview

This skill specializes in **surgical code modifications** - making only the necessary changes to fix reported issues while preserving all other code intact.

## Core Principles

1. **Minimal Changes**: Only modify the specific lines/sections causing the problem
2. **Precision**: Target exact locations without affecting surrounding code
3. **Preservation**: Maintain existing code style, comments, and structure
4. **Safety**: Keep unchanged code untouched to avoid introducing new bugs

## When to Invoke

Invoke this skill when:
- User reports a specific bug or error
- User asks to fix a particular issue in code
- User requests a targeted change to a specific function/method
- User wants to modify only a specific part of a file
- Debugging reveals a localized problem that needs fixing

## Usage Guidelines

### 1. Identify the Problem Area
- Locate the exact lines causing the issue
- Understand the context and dependencies
- Verify the problem through analysis

### 2. Plan the Fix
- Determine the minimal changes required
- Ensure changes won't break existing functionality
- Consider edge cases and side effects

### 3. Execute the Fix
- Make precise, targeted modifications
- Preserve existing code style and conventions
- Keep unrelated code untouched

### 4. Verify the Solution
- Check that the fix resolves the issue
- Confirm no new bugs were introduced
- Validate existing functionality still works

## Example Workflow

**Scenario**: User reports "save settings button doesn't work"

1. **Identify**: Check the `saveProviderSettings` function in App.vue
2. **Analyze**: Find that the function doesn't properly fetch provider config
3. **Fix**: Add proper API call to get config before saving
4. **Verify**: Test that settings now save correctly

## Best Practices

- **Read before modifying**: Always read the current file state first
- **Focus on the issue**: Don't refactor or optimize unrelated code
- **Preserve formatting**: Maintain indentation, spacing, and style
- **Document changes**: Add comments if the fix is non-obvious
- **Test thoroughly**: Ensure the fix works and doesn't break other features

## Output Standards

- Only output the necessary code changes
- Use precise Edit operations
- Preserve all existing code not related to the issue
- Follow existing project conventions and patterns