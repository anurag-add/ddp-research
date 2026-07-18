{
  "meta": {
    "game": "Explicit Air War Game",
    "players": ["RED", "BLUE"],
    "rounds": 3,
    "zero_sum": true
  },

  "actions": {
    "RED": ["HOLD", "LAUNCH_1", "LAUNCH_2"],
    "BLUE": ["HOLD", "LAUNCH_1", "LAUNCH_2"]
  },

  "states": {
    "S0": {"red": 0, "blue": 0},
    "S1": {"red": 0, "blue": 1},
    "S2": {"red": 0, "blue": 2},
    "S3": {"red": 1, "blue": 0},
    "S4": {"red": 1, "blue": 1},
    "S5": {"red": 1, "blue": 2},
    "S6": {"red": 2, "blue": 0},
    "S7": {"red": 2, "blue": 1},
    "S8": {"red": 2, "blue": 2}
  },

  "initial_state": "S8",

  "terminal_utilities": {
    "S0": 0,
    "S1": -1,
    "S2": -2,
    "S3": 1,
    "S4": 0,
    "S5": -1,
    "S6": 2,
    "S7": 1,
    "S8": 0
  },

  "transitions": {

    /* ================= ROUND 1 ================= */

    "round_1": {
      "S8": {
        "HOLD": {
          "HOLD": {"S8": 1.0},
          "LAUNCH_1": {"S7": 1}, //red holds, blue launches 1 plane
          "LAUNCH_2": {"S6": 0.8,"S7": 0.2}  // red holds, blue launches 2 planes
        },
        "LAUNCH_1": {
          "HOLD": {"S5": 1.0},
          "LAUNCH_1": {"S7": 0.4, "S5": 0.4, "S8": 0.2},
          "LAUNCH_2": {"S7": 0.8,"S4": 0.2}
        },
        "LAUNCH_2": {
          "HOLD": {"S2": 0.8,"S5": 0.2},
          "LAUNCH_1": {"S5": 0.8,"S4": 0.2},
          "LAUNCH_2": {"S4": 0.6, "S8": 0.2, "S0": 0.2}
        }
      }
    },

    /* ================= ROUND 2 ================= */

    "round_2": {

      "S0": {
        "HOLD": {
          "HOLD": {"S0": 1.0},
          "LAUNCH_1": {"S0": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_1": {
          "HOLD": {"S0": 1.0},
          "LAUNCH_1": {"S0": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_2": {
          "HOLD": {"S0": 1.0},
          "LAUNCH_1": {"S0": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        }
      },

      "S1": {
        "HOLD": {
          "HOLD": {"S1": 1.0},
          "LAUNCH_1": {"S1": 1.0},
          "LAUNCH_2": {"S1": 1.0}
        },
        "LAUNCH_1": {
          "HOLD": {"S1": 1.0},
          "LAUNCH_1": {"S1": 1.0},
          "LAUNCH_2": {"S1": 1.0}
        },
        "LAUNCH_2": {
          "HOLD": {"S1": 1.0},
          "LAUNCH_1": {"S1": 1.0},
          "LAUNCH_2": {"S1": 1.0}
        }
      },

      "S2": {
        "HOLD": {
          "HOLD": {"S2": 1.0},
          "LAUNCH_1": {"S2": 1.0},
          "LAUNCH_2": {"S2": 1.0}
        },
        "LAUNCH_1": {
          "HOLD": {"S2": 1.0},
          "LAUNCH_1": {"S2": 1.0},
          "LAUNCH_2": {"S2": 1.0}
        },
        "LAUNCH_2": {
          "HOLD": {"S2": 1.0},
          "LAUNCH_1": {"S2": 1.0},
          "LAUNCH_2": {"S2": 1.0}
        }
      },

      "S3": {
        "HOLD": {
          "HOLD": {"S3": 1.0},
          "LAUNCH_1": {"S3": 1.0},
          "LAUNCH_2": {"S3": 1.0}
        },
        "LAUNCH_1": {
          "HOLD": {"S3": 1.0},
          "LAUNCH_1": {"S3": 1.0},
          "LAUNCH_2": {"S3": 1.0}
        },
        "LAUNCH_2": {
          "HOLD": {"S3": 1.0},
          "LAUNCH_1": {"S3": 1.0},
          "LAUNCH_2": {"S3": 1.0}
        }
      },

      "S4": {  //non terminal unique
        "HOLD": {
          "HOLD": {"S4": 1.0},
          "LAUNCH_1": {"S3": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_1": {
          "HOLD": {"S3": 1.0},
          "LAUNCH_1": {"S4": 0.5, "S0": 0.5},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_2": {
          "HOLD": {"S0": 1.0},
          "LAUNCH_1": {"S0": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        }
      },

      "S5": {  // non terminal, reverse of s7
        "HOLD": {
          "HOLD": {"S0": 1.0},
          "LAUNCH_1": {"S0": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_1": {
          "HOLD": {"S0": 1.0},
          "LAUNCH_1": {"S0": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_2": {
          "HOLD": {"S0": 1.0},
          "LAUNCH_1": {"S0": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        }
      },

      "S6": {  // terminal
        "HOLD": {
          "HOLD": {"S6": 1.0},
          "LAUNCH_1": {"S6": 1.0},
          "LAUNCH_2": {"S6": 1.0}
        },
        "LAUNCH_1": {
          "HOLD": {"S6": 1.0},
          "LAUNCH_1": {"S6": 1.0},
          "LAUNCH_2": {"S6": 1.0}
        },
        "LAUNCH_2": {
          "HOLD": {"S6": 1.0},
          "LAUNCH_1": {"S6": 1.0},
          "LAUNCH_2": {"S6": 1.0}
        }
      },

      "S7": {
        "HOLD": {
          "HOLD": {"S7": 1.0},
          "LAUNCH_1": {"S6": 1.0},
          "LAUNCH_2": {"S3": 1.0}
        },
        "LAUNCH_1": {
          "HOLD": {"S6": 1.0},
          "LAUNCH_1": {"S7": 0.5, "S3": 0.5},
          "LAUNCH_2": {"S3": 1.0}
        },
        "LAUNCH_2": {
          "HOLD": {"S3": 1.0},
          "LAUNCH_1": {"S3": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        }
      }

      "S8": { // same as from R1
        "HOLD": {
          "HOLD": {"S8": 1.0},
          "LAUNCH_1": {"S7": 1}, //red holds, blue launches 1 plane
          "LAUNCH_2": {"S6": 0.8,"S7": 0.2}  // red holds, blue launches 2 planes
        },
        "LAUNCH_1": {
          "HOLD": {"S5": 1.0},
          "LAUNCH_1": {"S7": 0.4, "S5": 0.4, "S8": 0.2},
          "LAUNCH_2": {"S7": 0.8,"S4": 0.2}
        },
        "LAUNCH_2": {
          "HOLD": {"S2": 0.8,"S5": 0.2},
          "LAUNCH_1": {"S5": 0.8,"S4": 0.2},
          "LAUNCH_2": {"S4": 0.6, "S8": 0.2, "S0": 0.2}
        }
      }
    },

    /* ================= ROUND 3 (FULLY INLINED) ================= */

    "round_3": {

      "S0": {
        "HOLD": {
          "HOLD": {"S0": 1.0},
          "LAUNCH_1": {"S0": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_1": {
          "HOLD": {"S0": 1.0},
          "LAUNCH_1": {"S0": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_2": {
          "HOLD": {"S0": 1.0},
          "LAUNCH_1": {"S0": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        }
      },

      "S3": {
        "HOLD": {
          "HOLD": {"S3": 1.0},
          "LAUNCH_1": {"S3": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_1": {
          "HOLD": {"S3": 1.0},
          "LAUNCH_1": {"S3": 0.6, "S0": 0.4},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_2": {
          "HOLD": {"S0": 1.0},
          "LAUNCH_1": {"S0": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        }
      },

      "S4": {
        "HOLD": {
          "HOLD": {"S4": 1.0},
          "LAUNCH_1": {"S3": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_1": {
          "HOLD": {"S3": 1.0},
          "LAUNCH_1": {"S4": 0.4, "S0": 0.6},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_2": {
          "HOLD": {"S0": 1.0},
          "LAUNCH_1": {"S0": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        }
      },

      "S6": {
        "HOLD": {
          "HOLD": {"S6": 1.0},
          "LAUNCH_1": {"S3": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_1": {
          "HOLD": {"S3": 1.0},
          "LAUNCH_1": {"S6": 0.3, "S0": 0.7},
          "LAUNCH_2": {"S0": 1.0}
        },
        "LAUNCH_2": {
          "HOLD": {"S0": 1.0},
          "LAUNCH_1": {"S0": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        }
      },

      "S7": {
        "HOLD": {
          "HOLD": {"S7": 1.0},
          "LAUNCH_1": {"S6": 1.0},
          "LAUNCH_2": {"S3": 1.0}
        },
        "LAUNCH_1": {
          "HOLD": {"S6": 1.0},
          "LAUNCH_1": {"S7": 0.4, "S3": 0.6},
          "LAUNCH_2": {"S3": 1.0}
        },
        "LAUNCH_2": {
          "HOLD": {"S3": 1.0},
          "LAUNCH_1": {"S3": 1.0},
          "LAUNCH_2": {"S0": 1.0}
        }
      }
    }
  }
}
