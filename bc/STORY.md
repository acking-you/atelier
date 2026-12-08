# 《不重逢》 version 5: the story

A river flows one way. The film is one ink handscroll in one take, with no cuts: the camera
travels with a small boat from a village pier at dawn to the open sea at the next sunrise, and
the shore slides past it for five and a half minutes. Whoever stands on the shore is left behind,
however fast they run.

How it is drawn is in [DESIGN.md](DESIGN.md); the numbers below are the ones in
`bc/film/journey.py`, `bc/film/scenery.py` and `bc/film/acts.py`.

## Who is who

- **I**: the one in the boat. A child when the boat leaves, carried by the river; then he stands
  up, takes the pole and works the boat himself, a youth and then a man by the time the river is
  wide (147.5 to 163). The boat keeps its place in the picture; the world passes.
- **He**: the same child, who stays on the pier with a red kite at the moment the other steps
  into the boat (18.64). He is every stage of a life that cannot come along. He runs along the
  shore, keeping pace, for as long as there is shore.
- **The red kite**: the one saturated colour on the paper besides the sun and the seals. Held by
  him; then a red speck far behind; then gone in the rain. At the end it comes back free, with
  nobody holding the string.
- **Everyone else**: a grandmother at the pier, other children with pale kites and other boats,
  people cutting rice, a queue of boats in the rain, friends and a girl on two bridges. Each is
  met once, and passed.

## What it says

The owner's reading of the song is the film's subject: life is one farewell after another; each
stage has its own joys and its own pains; nobody comes back from growing up. Nothing in the film
is a villain and nothing is cured: the river simply does not stop, and the last sunrise is warm
and open.

Three inscriptions in the owner's own words are written into the picture where it has room for
them (`bc/film/words.py`): at 149.75 on the wide river after the first parting, at 203.64 over
the water town, at 318.64 on the open sea, the last with a seal.

No lyric is written anywhere in this repository. The table names a section's lines by their
0-based LRC index; the sung line itself is burnt in only by the owner's render
([DESIGN.md](DESIGN.md#render)).

## The journey

| Time (s) | Section, LRC lines | The scroll | The people |
| --- | --- | --- | --- |
| 0.00 to 18.64 | intro | Bare paper. Far ranges, a village of two houses, a willow, blossom trees and a pier come up out of the dawn mist (0.4 to 9.0); the sun is a red disc low over the range. Title and artist as a vertical inscription with a seal, upper left (3.08 to 9.2). | He comes out of the house with the kite (9.9) and walks to the end of the pier (14.4); his grandmother follows (10.4 to 17.4). |
| 18.64 to 36.42 | v1a, 14 to 17 | The boat leaves the pier and comes out to mid-river (20.3 to 27.7); the camera eases back from 1.14 to 1.0. A spring shore. | One boy steps down into the boat (18.64 to 19.9); the same boy is still on the pier with the kite. The grandmother's hand goes up (19.0 to 33.0). He sets off along the shore beside the boat and stops at a signpost (33.24 to 35.7). |
| 36.42 to 54.19 | v1b, 19 to 22 | The air goes still: his kite sinks into a blossom tree and is caught (42.27). Petals leave the tree and settle on the water. | He tugs three times (43.5, 44.6, 45.7); the kite comes free (46.3) and he runs on. |
| 54.19 to 71.97 | inter1 | A creek with a small footbridge (63.4); swallows over the water. | In the boat the child stands and waves across (58.4 to 63.2); he runs over the bridge. |
| 71.97 to 89.75 | v2, 24 to 27 | A landing: the boat swings in close to the shore and out again (73.5 to 86.5). The camera comes closer than anywhere else in the film (1.3 at 77.6 to 81.2). | He waits at the water's edge (77.6 to 83.4), turns to the boat and reaches down for it; the child in the boat half rises and reaches up (76.9 to 82.2). Each keeps the other in sight and turns as the boat goes by under the landing. Their hands do not meet. |
| 89.75 to 107.53 | pre1, 29 to 32 | The path climbs to the top of the cliffs; noon, then the grey of the gorge. Other children with pale kites come onto the path (from 88) and other small boats onto the river. | Is everyone like this? Everyone is. He runs uphill among them, the only red kite. |
| 107.53 to 127.53 | lift1 | The gorge: cliffs with a thin waterfall, the river at its fastest, the camera back to 0.9 and lifted. | A line of children runs the ridge, kites streaming ahead of them, downstream. |
| 127.53 to 147.53 | ch1, 34 and 35 | The land ends: the top falls to a headland and a last rock (126.9). On the chorus's hit the wind turns (127.6 to 130.2) and blows the kites back over the land. The camera pulls back to 0.8; the headland slides away behind. | He stops on the last rock. In the boat the child turns to look back (128.3 to 146.4); a hand goes up and does not wave (138.4 to 143.6). |
| 147.53 to 163.08 | inter2 | The wide river in golden light, a low sun on the left, geese. The first inscription is written a character at a time (149.75; gone by 160.86). Far behind, the kite is a red speck (140 to 184). | Growing up is taking the pole. The child gets to his feet (150.6 to 152.2), bends for the pole that lay over the stern (152.6 to 153.9) and poles the boat, one stroke to a bar: set ahead on the first beat, leaned on while the boat goes by it, lifted and carried forward. Stroke by stroke he is taller: a child's body at 147.5, a youth's at 156, a man's at 163. |
| 163.08 to 180.86 | v3, 37 to 40 | The autumn plain: a bare tree, a tree in yellow leaf, haystacks, a far pagoda; four people cut rice, bending and rising on the beat. | The man poles on, in the same time as the reapers. |
| 180.86 to 198.64 | pre2, 42 to 45 | Rain: the far layers wash out (178.4 to 183), rings open on the water, the images in the water break up. Three more boats fall in beside his (183 to 189), every rider in the same straw hat and cape. A city wall and its gate tower come up on the shore. | He lays the pole down (178.2 to 179.4) and sits; hat and cape on (179.3). He looks back once (196.9 to 199.4): the red speck is gone. |
| 198.64 to 216.42 | lift2 | The rain stops into dusk. A water town: white houses, lanterns lit as they come into view, arched bridges. The other boats peel away. The second inscription, upper left (203.64; gone by 212.6). | His bow lantern is lit (200.86); hat and cape come off (203.2). |
| 216.42 to 236.42 | ch2, 47 and 48 | The first bridge (219.6): two friends wave and hop on the beat, turning to keep the boat in sight. The second (229.8): a girl under an umbrella; her free hand lifts a little, and no more. | He waves to the friends from his seat (218.4 to 223.0); for the girl he stands up in the boat (227.2 to 236.0) and looks back after her (232.8 to 236.2). The boat passes both. |
| 236.42 to 259.05 | bridge, 50 to 53 | Night. Tall blocks rise behind the old town (233.5 to 239), a paler skyline behind them; their windows light floor by floor on the section's accents, warm and a few cold, some put out and lit again; each block lays a column of light on the water. Rows of moored boats; the moon. The camera creeps in (1.0 to 1.14). On a bridge in the city (254.6) a small figure in white stands with the red kite held to his chest (248.6 to 260.4). | He gets to his feet (252.6) and stands until the city is gone (261.4). |
| 259.05 to 278.08 | ch3, 55 and 56 | The band stops. The windows go out, the city dissolves into mist (259.2 to 262.4), the bow lantern goes out. What is left is a reed marsh under the moon, three egrets, the river almost still and the water nearly a mirror. | He sits. He turns to look back (265.3 to 277.9) and holds a hand up, still (268.4 to 276.6). |
| 278.08 to 303.08 | ch4, 58 and 59 | Sunrise: the red sun comes up out of the sea on the hit (278.3). The kite comes from behind, free, crosses over the boat (279 to 289) and grows small toward the sun. | He stands (280), looks up, reaches as the loose string goes over (284.2 to 287.6), and waves it goodbye (288.36 to 302.6). |
| 303.08 to 314.30 | last, 60 | The kite goes into the sun (311). The camera pulls back to 0.8: open water, the last geese. | He stands in the boat, small. |
| 314.30 to 337.50 | outro | The third inscription with its seal (318.64; gone by 332.4). The picture fades back to bare paper (330.2 to 334.8). | He sits down (315.4 to 317.0) and the boat goes on. |
