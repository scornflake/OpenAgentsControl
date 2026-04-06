<!-- Context: project-intelligence/business | Priority: high | Version: 1.0 | Updated: 2025-01-12 -->

# Business Domain

> Document the business context, problems solved, and value created.

## Quick Reference

- **Purpose**: Understand why this project exists
- **Update When**: Business direction changes, new features shipped, pivot
- **Audience**: Developers needing context, stakeholders, product team

## Project Identity

```
Project Name: support-trainer
Tagline: help support staff answer tickets by auto-answering for them as drafts for human review
Problem Statement: A high proportion of tickets are repedtive. We are seeking to automate some of the day to day workflow of answering questions
Solution: Training an LLM on past ticket questions and responses
```

## Target Users

| User Segment  | Who They Are                                        | What They Need                                                              | Pain Points                    |
|---------------|-----------------------------------------------------|-----------------------------------------------------------------------------|--------------------------------|
| Support Staff | Me. The person who has to answer tickets, most days | Anything to speed up the process                                            | Repeating myself, again and again |
| Users         | People who have bought shinywhitebox products       | Being able to get answers to their questions in a timely manner | Waiting days for me to respond |

## Value Proposition

**For Users**:
- Staff
  - Less "grind"
  - Quicker turnaround, quicker to get on to some other real work
  - Reducing the feeling of resentment towards users... for asking questions.
- Users
  - Getting answers quicker
  - Feeling like they are heard, quicker

**For Business**:
- Less user churn due to frustration
- Happier support stagg

## Success Metrics

| Metric | Definition | Target | Current |
|--------|------------|--------|---------|
| [Metric 1] | [What it measures] | [Goal] | [Actual] |
| [Metric 2] | [What it measures] | [Goal] | [Actual] |

## Business Model (if applicable)

```
Revenue Model: [How the business makes money]
Pricing Strategy: [If applicable]
Unit Economics: [CAC, LTV, etc.]
Market Position: [Where we fit in the market]
```

## Key Stakeholders

| Role | Name | Responsibility | Contact |
|------|------|----------------|---------|
| [Product Owner] | [Name] | [What they own] | [Contact] |
| [Tech Lead] | [Name] | [What they own] | [Contact] |
| [Business Lead] | [Name] | [What they own] | [Contact] |

## Roadmap Context

**Current Focus**: Trying to get **any** model trained to an extent that it can answer basic questions without a) saying stupid crap or b) saying **wrong** things, making things up. 
**Next Milestone**: Figure out how to turn this into a service that is integrated with Zendesk 
**Long-term Vision**: Hands off "auto drafts" of **some** tickets, where the model can determine, with acccuracy, that it has a reasonable answer.

## Business Constraints

- [Constraint 1] - [Why it exists]
- [Constraint 2] - [Why it exists]

## Onboarding Checklist

- [ ] Understand the problem statement
- [ ] Identify target users and their needs
- [ ] Know the key value proposition
- [ ] Understand success metrics
- [ ] Know who the stakeholders are
- [ ] Understand current business constraints

## Related Files

- `technical-domain.md` - How this business need is solved technically
- `business-tech-bridge.md` - Mapping between business and technical
- `decisions-log.md` - Business decisions with context
