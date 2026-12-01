# Two-column group list

## Problem

An instructor reviewing the class has to scan one long list. Every line is a student name plus a group number, so the eight groups are hard to compare. The names need to sit in two columns, with each group kept together, so the instructor can read across from one group to the next.

## User

An instructor reviewing how the whole class was grouped.

## Acceptance criteria

Check these on the screen. The current look stays: grey background, bold text, red names, blue `GROUP` labels, and a red `GROUPS` heading.

1. On a window at least 800px wide, the names are in two columns.
2. The first row is group 1 on the left and group 2 on the right. The next row is group 3 on the left and group 4 on the right. The same pairing continues through group 7 on the left and group 8 on the right.
3. A taller group makes that whole row taller. The next pair starts below both sides of the row above.
4. Each line still reads `Name, GROUP N`, with `GROUP` in all caps. Names inside a group are alphabetical.
5. A horizontal line sits between groups. There is no line after the last row.
6. Below 800px, the names stack into one column in order: group 1, then 2, then 3, and so on through group 8. A horizontal line still sits between groups, and not after the last group.
7. Drag the window across 800px. The layout switches between two columns and one column, and no name moves into a different group.
8. If the class cannot be loaded, the screen shows `Could not load class data` and does not show columns.
9. If the class has no students, the screen shows `No students`.

## Data needed

The screen needs, for every group, the group number and the member names. It sorts those names alphabetically before drawing them.

The response also includes cluster counts, cluster centroids, and how many groups are missing a cluster. This screen does not show those fields.

## Endpoint contract

This feature does not add or change an endpoint. The page keeps calling the existing groups route and arranges the columns itself.

- Method: `GET`
- Path: `/api/groups`
- Request: no query parameters and no body

Success response: `200` with a JSON object.

| Field | Contents |
| --- | --- |
| `n_groups` | Number of groups. This class uses `8`. |
| `groups` | One object per group, groups 1 through 8, in that order. |
| `groups[].group` | Group number. |
| `groups[].members` | Student names in that group. Names only. The route does not sort them. |
| `groups[].cluster_counts` | Map of each cluster label in the class (`"0"`, `"1"`, `"2"`) to how many of that group's members are in it, including zeroes. Not shown on this screen. |
| `clusters` | One object per cluster that appears, sorted by cluster number. Each has `cluster`, `students` (how many students are in it), and `centroid` (four numbers). Not shown on this screen. |
| `groups_missing_a_cluster` | How many groups have a count of 0 for at least one cluster in the class. Not shown on this screen. |

```json
{
  "n_groups": 8,
  "groups": [
    {
      "group": 1,
      "members": ["Ananya Katta", "Sterling McIver-Heyward"],
      "cluster_counts": {"0": 2, "1": 2, "2": 1}
    }
  ],
  "clusters": [
    {
      "cluster": 0,
      "students": 14,
      "centroid": [1.7857142857142854, 2.5, 2.428571428571429, 4.285714285714286]
    }
  ],
  "groups_missing_a_cluster": 0
}
```

The example shows the shape. `members` in the live response is the full name list for that group, not a sorted sample.

Error response: `500` with this JSON body.

```json
{ "error": "Could not load class data" }
```

## Screen

The two-column layout replaces the current one-column list. There is no second page and no switch back to one column on a wide window.

The heading stays `GROUPS`. The background stays grey. All text stays bold. Names and the heading stay red. Each `GROUP` number stays blue.

On a window at least 800px wide, groups are paired left to right, then down:

| Left | Right |
| --- | --- |
| Group 1 names, each line `Name, GROUP 1` | Group 2 names, each line `Name, GROUP 2` |
| horizontal line | horizontal line |
| Group 3 names | Group 4 names |
| horizontal line | horizontal line |
| Group 5, then group 7, with a line between those rows | Group 6, then group 8, with a line between those rows |

On a window narrower than 800px, that same list becomes one column in group order 1 through 8, with a horizontal line between groups.
