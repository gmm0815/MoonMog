"""
Moments of inertia and center of mass of a top-mounted deployable boom with a
parabolic dish at its tip.

Coordinate frame (origin at the boom hinge, which sits on the bus top deck at z = 0):
  - Z points up, away from the top deck. Y points along the deck.
  - The hinge rotates about X.
  - Stowed:   boom lowered toward the deck (+Y) as far as it can go, stopping
              when the bottom of the dish rim is stow_gap above the deck
  - Deployed: boom points straight up along +Z
  - Dish boresight points along +X in both cases

Functions:
  calculate_mois()   master function: sizes the dish and boom from a dish
                     diameter, then calls the two functions below
  moi_stowed()       moments of inertia and center of mass, boom stowed
  moi_deployed()     moments of inertia and center of mass, boom deployed

Each function lists its own inputs in its docstring. All units are SI
(kg, m), angles in degrees, and moments of inertia are in kg*m^2.

Assumptions:
  - Boom is a thin-walled, uniform tube.
  - Dish is a thin, shallow paraboloid shell with uniform mass per area.
  - Dish vertex sits on the boom axis at the boom tip, so the dish center of
    mass is half the dish depth out along the boresight (+X).
  - Boom length is set by the dish radius:
    boom_length = dish_radius + clearance, but not less than min_boom_length.
  - Stow angle is the lowest the boom can go with the dish rim stow_gap above
    the deck: sin(stow_angle) = (dish_radius + stow_gap) / boom_length.
    If the boom is too short to lower at all, the stow angle is 90 deg.

Note: the placeholder default values in calculate_mois() are not real
hardware data. Replace them with figures from your reference designs.
"""

import math


def moi_stowed(boom_mass_per_m, boom_length, boom_radius,
               dish_mass, dish_radius, dish_focal_length, stow_angle_deg):
    """
    Stowed: boom tilted up from +Y by stow_angle_deg (rotation about X).
    Dish center of mass at (half dish depth, L*cos(angle), L*sin(angle)).

    Inputs:
      boom_mass_per_m    boom mass per meter of length [kg/m]
      boom_length        boom length from hinge to tip [m]
      boom_radius        outer radius of the boom tube [m]
      dish_mass          mass of the dish [kg]
      dish_radius        rim radius of the dish (half the diameter) [m]
      dish_focal_length  focal length of the dish [m]
      stow_angle_deg     angle of the stowed boom above the top deck [deg]

    Returns a dictionary:
      Ixx, Iyy, Izz      moments of inertia about the X, Y, Z axes through the hinge [kg*m^2]
      Ixy, Ixz, Iyz      products of inertia (sum of m*x*y etc.) [kg*m^2]
      cg_x, cg_y, cg_z   center of mass of boom + dish relative to the hinge [m]
    """

    boom_mass = boom_mass_per_m * boom_length
    dish_depth = dish_radius**2 / (4 * dish_focal_length)
    angle = math.radians(stow_angle_deg)
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)

    # Boom: rod rotating about its end (end-over-end) and about its own axis
    boom_end_over_end = (1 / 3) * boom_mass * boom_length**2
    boom_about_own_axis = boom_mass * boom_radius**2

    # Dish about its own center of mass
    dish_about_boresight = 0.5 * dish_mass * dish_radius**2
    dish_about_side_axis = dish_mass * (dish_radius**2 / 4 + dish_depth**2 / 12)

    # Dish center of mass position relative to the hinge
    x = dish_depth / 2              # along boresight
    y = boom_length * cos_a         # along deck
    z = boom_length * sin_a         # height above deck

    Ixx = boom_end_over_end + dish_about_boresight + dish_mass * (y**2 + z**2)
    Iyy = (boom_end_over_end * sin_a**2 + boom_about_own_axis * cos_a**2
           + dish_about_side_axis + dish_mass * (x**2 + z**2))
    Izz = (boom_end_over_end * cos_a**2 + boom_about_own_axis * sin_a**2
           + dish_about_side_axis + dish_mass * (x**2 + y**2))
    Ixy = dish_mass * x * y
    Ixz = dish_mass * x * z
    Iyz = (boom_end_over_end - boom_about_own_axis) * sin_a * cos_a + dish_mass * y * z

    # Center of mass (boom center is halfway along the boom)
    total_mass = boom_mass + dish_mass
    cg_x = dish_mass * x / total_mass
    cg_y = (boom_mass * y / 2 + dish_mass * y) / total_mass
    cg_z = (boom_mass * z / 2 + dish_mass * z) / total_mass

    return {"Ixx": Ixx, "Iyy": Iyy, "Izz": Izz,
            "Ixy": Ixy, "Ixz": Ixz, "Iyz": Iyz,
            "cg_x": cg_x, "cg_y": cg_y, "cg_z": cg_z}


def moi_deployed(boom_mass_per_m, boom_length, boom_radius,
                 dish_mass, dish_radius, dish_focal_length):
    """
    Deployed: boom straight up along +Z.
    Dish center of mass at (half dish depth, 0, boom_length).

    Inputs:
      boom_mass_per_m    boom mass per meter of length [kg/m]
      boom_length        boom length from hinge to tip [m]
      boom_radius        outer radius of the boom tube [m]
      dish_mass          mass of the dish [kg]
      dish_radius        rim radius of the dish (half the diameter) [m]
      dish_focal_length  focal length of the dish [m]

    Returns a dictionary:
      Ixx, Iyy, Izz      moments of inertia about the X, Y, Z axes through the hinge [kg*m^2]
      Ixy, Ixz, Iyz      products of inertia (sum of m*x*y etc.) [kg*m^2]
      cg_x, cg_y, cg_z   center of mass of boom + dish relative to the hinge [m]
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
    z = boom_length         # height above deck

    Ixx = boom_end_over_end + dish_about_boresight + dish_mass * z**2
    Iyy = boom_end_over_end + dish_about_side_axis + dish_mass * (x**2 + z**2)
    Izz = boom_about_own_axis + dish_about_side_axis + dish_mass * x**2
    Ixz = dish_mass * x * z

    # Center of mass (boom center is halfway along the boom)
    total_mass = boom_mass + dish_mass
    cg_x = dish_mass * x / total_mass
    cg_y = 0.0
    cg_z = (boom_mass * z / 2 + dish_mass * z) / total_mass

    return {"Ixx": Ixx, "Iyy": Iyy, "Izz": Izz,
            "Ixy": 0.0, "Ixz": Ixz, "Iyz": 0.0,
            "cg_x": cg_x, "cg_y": cg_y, "cg_z": cg_z}


def calculate_mois(dish_diameter,
                   areal_density=1.5,
                   focal_ratio=0.4,
                   boom_mass_per_m=1.0,
                   boom_radius=0.02,
                   clearance=0.2,
                   stow_gap=0.05,
                   min_boom_length=0.5):
    """
    Master function: size the dish and boom from the dish diameter, then
    return the derived sizes plus the stowed and deployed results.

    Inputs:
      dish_diameter          dish aperture diameter [m]
      areal_density          dish mass per unit aperture area [kg/m^2]
      focal_ratio            dish focal length divided by diameter (f/D) [-]
      boom_mass_per_m        boom mass per meter of length [kg/m]
      boom_radius            outer radius of the boom tube [m]
      clearance              boom length beyond the dish radius, so that
                             boom_length = dish_radius + clearance [m]
      stow_gap               gap between the bottom of the dish rim and the
                             top deck when stowed [m]
      min_boom_length        shortest boom allowed [m]

    Returns a dictionary:
      dish_diameter, dish_mass, dish_focal_length,
      boom_length, boom_mass, stow_angle_deg
      stowed             output of moi_stowed()
      deployed           output of moi_deployed()
    """

    dish_radius = dish_diameter / 2
    dish_mass = areal_density * math.pi * dish_radius**2
    dish_focal_length = focal_ratio * dish_diameter

    # Boom length set by the dish radius
    boom_length = max(min_boom_length, dish_radius + clearance)

    # Stow as low as possible: dish rim stops stow_gap above the deck.
    # If the boom is too short to lower at all, it stays vertical (90 deg).
    sin_stow = min(1.0, (dish_radius + stow_gap) / boom_length)
    stow_angle_deg = math.degrees(math.asin(sin_stow))

    shared_inputs = dict(boom_mass_per_m=boom_mass_per_m,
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
        "stow_angle_deg": stow_angle_deg,
        "stowed": moi_stowed(stow_angle_deg=stow_angle_deg, **shared_inputs),
        "deployed": moi_deployed(**shared_inputs),
    }


if __name__ == "__main__":
    # Sweep dish diameters from 0.5 m to 3.0 m
    for diameter in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]:
        result = calculate_mois(diameter)
        stowed = result["stowed"]
        deployed = result["deployed"]
        print(f"D = {diameter:.1f} m | dish {result['dish_mass']:.2f} kg | "
              f"boom {result['boom_length']:.2f} m, {result['boom_mass']:.2f} kg | "
              f"stow angle {result['stow_angle_deg']:.1f} deg")
        print(f"   stowed:   Ixx={stowed['Ixx']:.3f}  Iyy={stowed['Iyy']:.3f}  "
              f"Izz={stowed['Izz']:.3f}  Ixy={stowed['Ixy']:.3f}  "
              f"Ixz={stowed['Ixz']:.3f}  Iyz={stowed['Iyz']:.3f}  "
              f"cg_z={stowed['cg_z']:.3f} m")
        print(f"   deployed: Ixx={deployed['Ixx']:.3f}  Iyy={deployed['Iyy']:.3f}  "
              f"Izz={deployed['Izz']:.3f}  Ixz={deployed['Ixz']:.3f}  "
              f"cg_z={deployed['cg_z']:.3f} m")
