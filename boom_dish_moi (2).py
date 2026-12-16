"""
Moments of inertia of a deployable boom with a parabolic dish at its tip.

Coordinate frame (origin at the boom hinge, hinge rotates about X):
  - Stowed:   boom points along +Z
  - Deployed: boom points along +Y
  - Dish boresight points along +X in both cases

Functions:
  calculate_mois()   master function: sizes the dish and boom from a dish
                     diameter, then calls the two functions below
  moi_stowed()       moments of inertia with the boom stowed
  moi_deployed()     moments of inertia with the boom deployed

Each function lists its own inputs in its docstring. All units are SI
(kg, m), and moments of inertia are in kg*m^2.

Assumptions:
  - Boom is a thin-walled, uniform tube.
  - Dish is a thin, shallow paraboloid shell with uniform mass per area.
  - Dish vertex sits on the boom axis at the boom tip, so the dish center of
    mass is half the dish depth out along the boresight.
  - Boom length = dish radius + clearance (but not less than min_boom_length).

Note: the placeholder default values below are not real hardware data.
Replace them with figures from your reference designs.
"""

import math


def moi_stowed(boom_mass_per_m, boom_length, boom_radius,
               dish_mass, dish_radius, dish_focal_length):
    """
    Stowed: boom along +Z, dish center of mass at (half dish depth, 0, boom_length).

    Inputs:
      boom_mass_per_m    boom mass per meter of length [kg/m]
      boom_length        boom length from hinge to tip [m]
      boom_radius        outer radius of the boom tube [m]
      dish_mass          mass of the dish [kg]
      dish_radius        rim radius of the dish (half the diameter) [m]
      dish_focal_length  focal length of the dish [m]

    Returns a dictionary [kg*m^2]:
      Ixx, Iyy, Izz      moments of inertia about the X, Y, Z axes through the hinge
      Ixy, Ixz, Iyz      products of inertia (sum of m*x*y etc.)
    """

    boom_mass = boom_mass_per_m * boom_length
    dish_depth = dish_radius**2 / (4 * dish_focal_length)

    # Boom: rod rotating about its end (end-over-end) and about its own axis
    boom_end_over_end = (1 / 3) * boom_mass * boom_length**2
    boom_about_own_axis = boom_mass * boom_radius**2

    # Dish about its own center of mass
    dish_about_boresight = 0.5 * dish_mass * dish_radius**2
    dish_about_side_axis = dish_mass * (dish_radius**2 / 4 + dish_depth**2 / 12)

    # Dish center of mass position relative to the hinge
    x = dish_depth / 2      # along boresight
    z = boom_length         # along boom

    Ixx = boom_end_over_end + dish_about_boresight + dish_mass * z**2
    Iyy = boom_end_over_end + dish_about_side_axis + dish_mass * (x**2 + z**2)
    Izz = boom_about_own_axis + dish_about_side_axis + dish_mass * x**2
    Ixz = dish_mass * x * z

    return {"Ixx": Ixx, "Iyy": Iyy, "Izz": Izz,
            "Ixy": 0.0, "Ixz": Ixz, "Iyz": 0.0}


def moi_deployed(boom_mass_per_m, boom_length, boom_radius,
                 dish_mass, dish_radius, dish_focal_length):
    """
    Deployed: boom along +Y, dish center of mass at (half dish depth, boom_length, 0).

    Inputs:
      boom_mass_per_m    boom mass per meter of length [kg/m]
      boom_length        boom length from hinge to tip [m]
      boom_radius        outer radius of the boom tube [m]
      dish_mass          mass of the dish [kg]
      dish_radius        rim radius of the dish (half the diameter) [m]
      dish_focal_length  focal length of the dish [m]

    Returns a dictionary [kg*m^2]:
      Ixx, Iyy, Izz      moments of inertia about the X, Y, Z axes through the hinge
      Ixy, Ixz, Iyz      products of inertia (sum of m*x*y etc.)
    """

    boom_mass = boom_mass_per_m * boom_length
    dish_depth = dish_radius**2 / (4 * dish_focal_length)

    # Boom: rod rotating about its end (end-over-end) and about its own axis
    boom_end_over_end = (1 / 3) * boom_mass * boom_length**2
    boom_about_own_axis = boom_mass * boom_radius**2

    # Dish about its own center of mass
    dish_about_boresight = 0.5 * dish_mass * dish_radius**2
    dish_about_side_axis = dish_mass * (dish_radius**2 / 4 + dish_depth**2 / 12)

    # Dish center of mass position relative to the hinge
    x = dish_depth / 2      # along boresight
    y = boom_length         # along boom

    Ixx = boom_end_over_end + dish_about_boresight + dish_mass * y**2
    Iyy = boom_about_own_axis + dish_about_side_axis + dish_mass * x**2
    Izz = boom_end_over_end + dish_about_side_axis + dish_mass * (x**2 + y**2)
    Ixy = dish_mass * x * y

    return {"Ixx": Ixx, "Iyy": Iyy, "Izz": Izz,
            "Ixy": Ixy, "Ixz": 0.0, "Iyz": 0.0}


def calculate_mois(dish_diameter,
                   areal_density=1.5,
                   focal_ratio=0.4,
                   boom_mass_per_m=1.0,
                   boom_radius=0.02,
                   clearance=0.2,
                   min_boom_length=0.5):
    """
    Master function: size the dish and boom from the dish diameter, then
    return the derived sizes plus the stowed and deployed moments of inertia.

    Inputs:
      dish_diameter      dish aperture diameter [m]
      areal_density      dish mass per unit aperture area [kg/m^2]
      focal_ratio        dish focal length divided by diameter (f/D) [-]
      boom_mass_per_m    boom mass per meter of length [kg/m]
      boom_radius        outer radius of the boom tube [m]
      clearance          gap between the dish rim and the hinge when deployed [m]
      min_boom_length    shortest boom allowed [m]

    Returns a dictionary:
      dish_diameter, dish_mass, dish_focal_length, boom_length, boom_mass
      stowed             output of moi_stowed()
      deployed           output of moi_deployed()
    """

    dish_radius = dish_diameter / 2
    dish_mass = areal_density * math.pi * dish_radius**2
    dish_focal_length = focal_ratio * dish_diameter
    boom_length = max(min_boom_length, dish_radius + clearance)

    inputs = dict(boom_mass_per_m=boom_mass_per_m,
                  boom_length=boom_length,
                  boom_radius=boom_radius,
                  dish_mass=dish_mass,
                  dish_radius=dish_radius,
                  dish_focal_length=dish_focal_length)

    return {
        "dish_diameter": dish_diameter,
        "dish_mass": dish_mass,
        "dish_focal_length": dish_focal_length,
        "boom_length": boom_length,
        "boom_mass": boom_mass_per_m * boom_length,
        "stowed": moi_stowed(**inputs),
        "deployed": moi_deployed(**inputs),
    }


if __name__ == "__main__":
    # Sweep dish diameters from 0.5 m to 3.0 m
    for diameter in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]:
        result = calculate_mois(diameter)
        stowed = result["stowed"]
        deployed = result["deployed"]
        print(f"D = {diameter:.1f} m | dish {result['dish_mass']:.2f} kg | "
              f"boom {result['boom_length']:.2f} m, {result['boom_mass']:.2f} kg")
        print(f"   stowed:   Ixx={stowed['Ixx']:.3f}  Iyy={stowed['Iyy']:.3f}  "
              f"Izz={stowed['Izz']:.3f}  Ixz={stowed['Ixz']:.3f}")
        print(f"   deployed: Ixx={deployed['Ixx']:.3f}  Iyy={deployed['Iyy']:.3f}  "
              f"Izz={deployed['Izz']:.3f}  Ixy={deployed['Ixy']:.3f}")
