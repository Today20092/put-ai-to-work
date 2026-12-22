---
name: reframe
description: >-
  Learn the expert vocabulary for what you are building, borrow terms from
  neighbouring fields, and get your description rewritten with them. Trigger:
  /reframe.
targets:
  - '*'
disable-model-invocation: true
agentsskills:
  license: MIT
  metadata:
    source: backnotprop/pstack skills/reframe
    commit: dc4938dcef15a2b1417cc5457a2e3a5b1bdade37
---
# Reframe

Teach the user the terms of art for what they are building, so they can search, ask and brief agents in the field's own vocabulary. Ground every term in their own files, code and description.

## 1. Pin the problem

If the description could name more than one problem, list the two or three it could be, each with the one term that names it and the sign that tells it apart. Pick the most likely and say why.

Done when one problem is named, with its term.

## 2. Teach the vocabulary

1. **Terms.** Give 8 to 12, ranked by how much each would change what gets built. For each: the term, its meaning in one plain sentence, the part of the user's description it names, one real project, paper or system that uses it that way (with a link), and what it lets them ask an agent for.
2. **Neighbouring fields.** Pick 2 or 3 that solved the same shape of problem under other names. For each: what carries over, where the analogy breaks, and which terms it brings back.
3. **Blind spots.** Name what the user left out but should care about.
4. **Rewrite.** Restate their description with the new terms.

## 3. Confirm every citation

Open each link and confirm it uses the term that way. Cut any citation you cannot confirm, and say how many you cut.

Done when every remaining link is opened and confirmed.
