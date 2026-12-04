{
  "format": "solidcraft/76",
  "name": "Untitled",
  "units": "mm",
  "params": [
    {
      "name": "d1",
      "expr": "60 mm",
      "unit": "mm",
      "model": true
    },
    {
      "name": "d2",
      "expr": "100 mm",
      "unit": "mm",
      "model": true
    }
  ],
  "features": [
    {
      "id": 1,
      "name": "Sketch1",
      "suppressed": false,
      "type": "sketch",
      "plane": {
        "type": "origin",
        "name": "XY"
      },
      "sketch": {
        "points": [
          {
            "id": "origin",
            "pos": [0.0, 0.0],
            "fixed": true
          },
          {
            "id": "p1",
            "pos": [0.0, 0.0],
            "fixed": false
          },
          {
            "id": "p2",
            "pos": [100.0, 0.0],
            "fixed": false
          },
          {
            "id": "p3",
            "pos": [100.0, 60.0],
            "fixed": false
          },
          {
            "id": "p4",
            "pos": [0.0, 60.0],
            "fixed": false
          }
        ],
        "curves": [
          {
            "id": "l1",
            "type": "line",
            "a": 1,
            "b": 2,
            "construction": false
          },
          {
            "id": "l2",
            "type": "line",
            "a": 2,
            "b": 3,
            "construction": false
          },
          {
            "id": "l3",
            "type": "line",
            "a": 3,
            "b": 4,
            "construction": false
          },
          {
            "id": "l4",
            "type": "line",
            "a": 4,
            "b": 1,
            "construction": false
          }
        ],
        "constraints": [
          {
            "id": "k1",
            "type": "horizontal",
            "l": 0
          },
          {
            "id": "k2",
            "type": "horizontal",
            "l": 2
          },
          {
            "id": "k3",
            "type": "vertical",
            "l": 1
          },
          {
            "id": "k4",
            "type": "vertical",
            "l": 3
          },
          {
            "id": "k5",
            "type": "coincident",
            "p": 0,
            "q": 1
          },
          {
            "id": "k6",
            "type": "length",
            "l": 1,
            "value": 60.0,
            "param": "d1",
            "text": [-8.0, -9.0]
          },
          {
            "id": "k7",
            "type": "length",
            "l": 0,
            "value": 100.0,
            "param": "d2",
            "text": [20.0, -10.0]
          }
        ],
        "counters": {
          "k": 7,
          "l": 4,
          "p": 4
        }
      }
    },
    {
      "id": 2,
      "name": "Extrude1",
      "suppressed": false,
      "body_names": [
        "Body1"
      ],
      "param_names": [
        "d3"
      ],
      "type": "extrude",
      "sketch": 1,
      "profiles": {
        "type": "curves",
        "loops": [
          [
            "l1",
            "l2",
            "l3",
            "l4"
          ]
        ],
        "sides": [
          [
            {
              "curve": "l1",
              "side": "left"
            },
            {
              "curve": "l2",
              "side": "left"
            },
            {
              "curve": "l3",
              "side": "left"
            },
            {
              "curve": "l4",
              "side": "left"
            }
          ]
        ]
      },
      "extent": {
        "distance": "5 mm",
        "convention": "total_distance",
        "direction": "positive"
      },
      "operation": "new_body"
    },
    {
      "id": 3,
      "name": "Hole1",
      "suppressed": false,
      "param_names": [
        "d4",
        "d5",
        "d6",
        "d7"
      ],
      "edge_names": [
        "F2:side:l4|F2:top",
        "F2:side:l1|F2:top"
      ],
      "face_names": [
        "F2:top"
      ],
      "type": "hole",
      "position": [10.0, 10.0, 5.0],
      "direction": [-0.0, 0.0, -1.0],
      "diameter": "8 mm",
      "hole": {
        "type": "drilled",
        "tip_angle": "118 deg"
      },
      "references": [
        {
          "edge": [0.0, 30.0, 5.0],
          "distance": "10 mm"
        },
        {
          "edge": [50.0, 0.0, 5.0],
          "distance": "10 mm"
        }
      ]
    },
    {
      "id": 4,
      "name": "RectangularPattern1",
      "suppressed": false,
      "param_names": [
        "d8",
        "d9",
        "d10",
        "d11"
      ],
      "type": "pattern",
      "features": [3],
      "pattern": {
        "type": "rectangular",
        "dir1": [1.0, 0.0, 0.0],
        "count1": "2",
        "spacing1": "80 mm",
        "dir2": [0.0, 1.0, 0.0],
        "count2": "2",
        "spacing2": "40 mm"
      }
    }
  ],
  "next_id": 5,
  "reserved_body_names": [
    "Body1"
  ],
  "next_component_color_index": 0
}