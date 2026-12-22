# Assignment 04 · Representation & Interactivity

## Shared shores

Open [index.html](index.html) in a WebGL-enabled browser with internet access for MapLibre. Keep the four web files together. No build, account or local server is required.

Marseille and Tuas have 14 cable systems each in this snapshot. Three systems at Marseille and five at Tuas list at least one of Google, Meta, Microsoft or Amazon. The map asks how much a landing count alone can tell us about participation in infrastructure.

### Pin-up exercise

1. Start at World. Explain what the 32 highlighted systems have in common. Choose Marseille, then Tuas. The map shows entire systems linked to the selected landing, including branches outside the viewport.
2. Select Google at Tuas and inspect Apricot. Switch to Meta. Why does the same system appear in both filters? Return to All systems before comparing the two sites again.
3. Switch off the contours. Ask a peer to find a landing without guidance and explain the dot size. Record where they hesitate and revise a label or symbol. Repeat the test.
4. Discuss how missing ownership information and planned systems affect the comparison. The map cannot establish network capacity, traffic or voting rights.

### Files and checks

[Representation & Interactivity.ipynb](<Representation & Interactivity.ipynb>) reproduces the counts using standard Python. The browser reads the same snapshot independently. HTML defines the controls, CSS manages the layout, and map.js creates layers, filters systems and handles selection.

[CODE_SOURCES.txt](CODE_SOURCES.txt) documents source material and AI generation. The [course brief](https://designpractices.org/assignments/04-representation/) asks students to develop and explain their own implementation. Use this example for study. Make and test your own changes, document them and present the map to peers.
