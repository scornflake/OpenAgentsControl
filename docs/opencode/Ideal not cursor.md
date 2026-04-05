# Things cursor does well
- Fast
- Very tidy
- Local embedding of the project which helps somewhat with memory
- Gets things right, guesses what I want most of the time, correctly
- PLAN mode
  - reworking plans
  - saving plans

# What I want in own system
- Speed (ideally)
  - parallel web requests
  - ability to search codebase quickly. i.e: not run grep every time I write a message.

- Ability to run vertically 
  - not nice looking at a horizontal (terminal like) view, it's too small height wise.

- Multiple sessions at once
  - while one is executing, I want to ask questions, and do further research

- Iterative Planning
  - With a validation step, using a different model 
  - TODO lists for plans

- Observation and review mid execution
  - Being able to 'see' what the changes are, as they are happening, is useful. It means you can begin a manual review immediately.

- Layered AGENTS.md
  - Per folder rules

- Memory
  - Own memory of what done in past, what worked, what didn't, **instead of relying on context only**
  - Build up a corpus of good info to help make future decisions better, more consistently

- Ideally nice in an IDE
  - But I can live without that if the rest of it can work really, really well

# Alternatives
- Look at Letta (memory based agentic TUI)


# Agent Solutions
## OpenAgentsControl
https://github.com/darrenhinde/OpenAgentsControl
OpenAgentsControl is an AI agent framework for OpenCode that implements a plan-first development workflow with approval-based execution, 
enabling production-ready code generation across multiple languages. It features specialized agents like ContextScout for pattern discovery 
and ExternalScout for live documentation, along with a token-efficient MVI (Minimal Viable Information) context system that teaches 
agents your coding patterns upfront. The framework emphasizes human-guided AI with approval gates before execution, 
editable agent behavior through markdown files, and team-ready repeatable results by storing patterns in version-controlled context files.


## micode
https://github.com/vtemian/micode
an OpenCode plugin that provides a structured workflow for software development through Brainstorm → Plan → Implement phases, 
with features like session continuity and parallel task execution. It uses role-based agents (Brainstormer, Planner, Executor) 
to guide users from idea refinement to implementation while maintaining context across sessions.

## Oh My OpenCode - Slim
https://github.com/alvinunreal/oh-my-opencode-slim
oh-my-opencode-slim is a streamlined fork of oh-my-opencode designed to consume fewer tokens while maintaining core functionality. 
It features six specialized agents (Orchestrator, Explorer, Oracle, Librarian, Designer, Fixer) with distinct roles for codebase management, 
strategic advice, knowledge retrieval, UI/UX design, and implementation. The tool supports multiple providers, parallel model execution via Council mode, 
and advanced features like cartography for codebase mapping and multiplexer integration for real-time agent monitoring.

Has some interesting definitions of roles in the agentic flow.
If this is 'slim' (six agents?!) then WTF would NOT be slim?

## OpenCode Workspace
https://github.com/kdcokenny/opencode-workspace
opencode-workspace is a bundled multi-agent orchestration harness for OpenCode that provides a complete AI development environment 
with 16 components including plugins, npm plugins, MCP servers, agents, skills, and commands. It features specialized agents 
(researcher, coder, scribe, reviewer) organized under plan/build orchestrators, along with security boundaries like read-only 
permissions for certain agents and web fetch restrictions. 

The bundle is designed to be customized and owned by users through OCX installation.

## Swarm Tools
https://github.com/joelhooks/swarm-tools
swarm-tools is a multi-agent coordination system for OpenCode and Claude Code that enables parallel task execution, 
learning capabilities, and session continuity. It uses a git-backed Hive for task tracking, semantic memory via Hivemind with embeddings, 
and Swarm Mail for agent communication. The system decomposes tasks into subtasks, spawns workers with file reservations to 
prevent conflicts, coordinates via event sourcing, and learns from outcomes to improve future performance.

# Considerations
From https://github.com/awesome-opencode/awesome-opencode

## Agent identity (experimental): improve agent identity awareness
Adds the model name to the context. Yay? Why is this useful?

## Background agents: 
https://github.com/kdcokenny/opencode-background-agents
Requires OCX and not sure I want it yet

## Dynamic Context Pruning
https://github.com/Opencode-DCP/opencode-dynamic-context-pruning
Dynamic context trimming.
Could be useful to ensure we're not sending crap, every turn.
**look at this one**

## Persistent Memory
https://github.com/awesome-opencode/awesome-opencode?tab=readme-ov-file

## Autonomous Agent Loop that doesn't break
https://github.com/Th0rgal/open-ralph-wiggum
pen Ralph Wiggum implements the Ralph Wiggum technique — an autonomous agentic loop where an AI coding agent (Claude Code, Codex, or OpenCode) 
receives the same prompt repeatedly until it completes a task. Each iteration, the AI sees its previous work in files and git history, 
enabling self-correction and incremental progress.






