"""Publication-inspired visualizations of rolling circles.

Adapted from the original computational companion notebook. All functions
return Matplotlib figures or animations; file I/O is managed by generate.py.
"""
from __future__ import annotations

from fractions import Fraction
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Circle, FancyArrow, FancyArrowPatch, Arc

from .curves import epicycloid, hypocycloid, aristotle_trajectories, rotation_count

def draw_equal_quincunx_with_arrows(radius=1.0, arrow_len=None):
    """
    Five equal circles (radius = radius) in quincunx.
    Outer four are tangent to the center circle (centers at distance d=2*radius).
    Dashed guide circle goes through the outer centers.
    Arrows start at the CENTER of each outer circle:
        top & bottom: upwards; left & right: downwards.
    The dashed guide is rendered BEHIND the disks (hidden where overlapped).
    """
    s = float(radius)
    if s <= 0:
        raise ValueError("radius must be positive.")

    d = 2.0 * s
    if arrow_len is None:
        arrow_len = 1.1 * s

    centers = {
        "top":    (0.0,  d),
        "right":  ( d,  0.0),
        "bottom": (0.0, -d),
        "left":   (-d,  0.0),
        "center": (0.0,  0.0),
    }
    # z-order: guide (1) < circles (3) < arrows (4)
    z_guide, z_circles, z_arrows = 1, 3, 4
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.set_aspect('equal')
    ax.axis('off')
    # --- dashed guide circle FIRST (behind) ---
    ax.add_patch(Circle((0.0, 0.0), d, ec="#4a5568", fc="none", lw=1.8, ls="--", zorder=z_guide))
    # --- disks on top of guide (opaque facecolors hide the dashed where overlapped) ---
    for key in ["top", "right", "bottom", "left", "center"]:
        cx, cy = centers[key]
        ax.add_patch(Circle((cx, cy), s, ec="#2b6cb0", fc="#e6eefc", lw=2, zorder=z_circles))
    # --- arrows on top ---
    def vertical_arrow_from_center(cx, cy, direction):
        if direction == "up":
            start, end = (cx, cy), (cx, cy + arrow_len)
        elif direction == "down":
            start, end = (cx, cy), (cx, cy - arrow_len)
        else:
            raise ValueError("direction must be 'up' or 'down'")
        a = FancyArrowPatch(
            start, end, arrowstyle='-|>', mutation_scale=16,
            lw=2.0, color='#44515c', zorder=z_arrows
        )
        ax.add_patch(a)
    vertical_arrow_from_center(*centers["top"],    "up")
    vertical_arrow_from_center(*centers["bottom"], "up")
    vertical_arrow_from_center(*centers["left"],   "down")
    vertical_arrow_from_center(*centers["right"],  "down")
    # limits include arrows
    pad = 0.3 * s
    x_pad = s + pad
    y_pad = max(s, arrow_len) + pad
    ax.set_xlim(-d - x_pad, d + x_pad)
    ax.set_ylim(-d - y_pad, d + y_pad)
    return fig


def draw_rolling_diagram(R=3, r=1, theta_deg=30):
    """
    Rolling-circle diagram with:
      - v drawn from the small-circle center (longer, tangent to center path),
      - ω curved arrow placed on TOP of the small circle (outside) to avoid crossings,
      - R and r shown as teal radius segments with midpoint labels.
    """
    theta = np.deg2rad(theta_deg)
    RR = R + r
    O = (0.0, 0.0)
    C = (RR*np.cos(theta), RR*np.sin(theta))
    fig, ax = plt.subplots(figsize=(6, 6))
    col, teal = '#1f2d3a', '#1f6f7a'
    # Dashed path of the rolling center
    ax.add_patch(Circle(O, RR, fill=False, ls='--', lw=1.5, color=col))
    # Circles
    ax.add_patch(Circle(O, R, fill=False, lw=2, color=col))
    ax.add_patch(Circle(C, r, fill=False, lw=2, color=col))
    # Direction from O to C
    ang = np.arctan2(C[1]-O[1], C[0]-O[0])
    # Radius R with midpoint label
    R_end = (O[0] + R*np.cos(ang), O[1] + R*np.sin(ang))
    ax.plot([O[0], R_end[0]], [O[1], R_end[1]], color='#1f6f7a', lw=2)
    R_mid = (O[0] + 0.5*R*np.cos(ang), O[1] + 0.5*R*np.sin(ang))
    ax.text(R_mid[0], R_mid[1], r"$R$", color='#1f6f7a', fontsize=12, ha='center', va='bottom')
    # Radius r with midpoint label
    r_end = (C[0] - r*np.cos(ang), C[1] - r*np.sin(ang))
    ax.plot([C[0], r_end[0]], [C[1], r_end[1]], color='#1f6f7a', lw=2)
    r_mid = (C[0] - 0.5*r*np.cos(ang), C[1] - 0.5*r*np.sin(ang))
    ax.text(r_mid[0], r_mid[1], r"$r$", color='#1f6f7a', fontsize=12, ha='center', va='bottom')
    # Velocity vector from small-circle center (tangent)
    vx, vy = np.cos(ang + np.pi/2), np.sin(ang + np.pi/2)
    v_len = 1.8
    ax.add_patch(FancyArrow(C[0], C[1], v_len*vx, v_len*vy,width=0.025, head_width=0.22, head_length=0.22, color='#1f6f7a'))
    ax.text(C[0] + v_len*vx + 0.12, C[1] + v_len*vy, r"$\vec{v}$", color='#1f6f7a', fontsize=12)
    # ω curved arrow OUTSIDE small circle, on top (absolute angles 70°→110°)
    arc_rad = 1.20 * r
    start_deg_abs, end_deg_abs = 70, 110
    arc = Arc(C, 2*arc_rad, 2*arc_rad, theta1=start_deg_abs, theta2=end_deg_abs, color='#1f6f7a', lw=2)
    ax.add_patch(arc)
    end_rad = np.deg2rad(end_deg_abs)
    hx = C[0] + arc_rad*np.cos(end_rad)
    hy = C[1] + arc_rad*np.sin(end_rad)
    tdx, tdy = -np.sin(end_rad), np.cos(end_rad)  # CCW tangent
    ax.add_patch(FancyArrow(hx-0.12*tdx, hy-0.12*tdy,0.12*tdx, 0.12*tdy,width=0.0, head_width=0.18, head_length=0.18,
                            color='#1f6f7a', length_includes_head=True))
    ax.text(hx + 0.22, hy + 0.18, r"$\omega$", color='#1f6f7a', fontsize=12)
    # Layout
    ax.set_aspect('equal', adjustable='box')
    ax.set_xlim(-RR-1.4, RR+1.8)
    ax.set_ylim(-RR-1.4, RR+1.8)
    ax.axis('off')
    return fig


def draw_coin(ax, center, radius, facecolor='#87CEEB', edgecolor='black',
              arm_angle=None, arm_len=None, armcolor='black', lw=3):
    """Draw a coin with an optional orientation arrow."""
    circ = Circle(center, radius, facecolor=facecolor, edgecolor=edgecolor, lw=lw)
    ax.add_patch(circ)
    # center dot
    ax.plot(center[0], center[1], 'o', color='black', ms=4)
    # orientation arrow
    if arm_angle is not None:
        if arm_len is None:
            arm_len = radius * 0.9
        x0, y0 = center
        x1 = x0 + arm_len * np.cos(arm_angle)
        y1 = y0 + arm_len * np.sin(arm_angle)
        arr = FancyArrow(x0, y0, x1 - x0, y1 - y0, width=0.03*radius, head_width=0.25*radius, head_length=0.25*radius,
                         color=armcolor, length_includes_head=True)
        ax.add_patch(arr)

def tangent_center(big_c, R, r, angle):
    """Center of a small circle tangent to the big circle at polar angle 'angle'."""
    return (big_c[0] + (R + r) * np.cos(angle),
            big_c[1] + (R + r) * np.sin(angle))

def draw_scene(ax, big_center, R, r, mode='left',
               big_color='#87CEEB', small_color='#B0E0E6'):
    """Draw one panel (left or right)."""
    # Big coin
    draw_coin(ax, big_center, R, facecolor=big_color, lw=3)
    # Top small coin (tangent at 90°) with downward arrow
    top_c = tangent_center(big_center, R, r, np.pi/2)
    draw_coin(ax, top_c, r, facecolor=big_color, lw=3, arm_angle=-np.pi/2)
    if mode == 'left':
        # Two tangent small coins at 210° and 330° with angled arrows
        c1 = tangent_center(big_center, R, r, np.deg2rad(210))
        c2 = tangent_center(big_center, R, r, np.deg2rad(330))
        draw_coin(ax, c1, r, facecolor=small_color, edgecolor='#6b6b6b', arm_angle=np.deg2rad(30))
        draw_coin(ax, c2, r, facecolor=small_color, edgecolor='#6b6b6b', arm_angle=np.deg2rad(150))
    else:
        # Three tangent coins: left (180°), right (0°), bottom (270°)
        left_c   = tangent_center(big_center, R, r, np.pi)
        right_c  = tangent_center(big_center, R, r, 0.0)
        bottom_c = tangent_center(big_center, R, r, -np.pi/2)
        # Left & right coins: arrows up
        draw_coin(ax, left_c,  r, facecolor=small_color, edgecolor='#6b6b6b', arm_angle=-np.pi/2)
        draw_coin(ax, right_c, r, facecolor=small_color, edgecolor='#6b6b6b', arm_angle=-np.pi/2)
        # Bottom coin: arrow DOWN (fixed)
        draw_coin(ax, bottom_c, r, facecolor=small_color, edgecolor='#6b6b6b', arm_angle=-np.pi/2)

def plot_coin_orientations(r=0.6, k=3, center_distance=8.0):
    """Render the two orientation diagrams."""
    R = k * r  # enforce R = k r
    fig, ax = plt.subplots(figsize=(10, 5))
    left_center  = (-center_distance/2, 0.0)
    right_center = ( center_distance/2, 0.0)
    draw_scene(ax, left_center,  R, r, mode='left')
    draw_scene(ax, right_center, R, r, mode='right')
    # Labels (a) and (b) under each panel
    y_label = - (R + r) - 0.8
    ax.text(left_center[0],  y_label, '(a)', fontsize=14, ha='center', va='top')
    ax.text(right_center[0], y_label, '(b)', fontsize=14, ha='center', va='top')
    # Layout
    extent = center_distance/2 + (R + r) + 1.0
    ax.set_xlim(-extent, extent)
    ax.set_ylim(- (R + r) - 1.5, (R + r) + 1.5)
    ax.set_aspect('equal', adjustable='box')
    ax.axis('off')
    return fig


def plot_aristotle_wheel(R=2.0, r=1.0):
    """
    Plot Aristotle's Wheel Paradox diagram for two concentric rolling circles.

    Parameters
    ----------
    R : float
        Radius of the larger circle.
    r : float
        Radius of the smaller circle.
    """
    theta = np.linspace(0, 2 * np.pi, 600)

    x_R, y_R, x_r, y_r = aristotle_trajectories(theta, R, r)

    # Center line at y = R, spanning exactly 2πR
    x_line = [0.0, 2 * np.pi * R]
    y_line = [R, R]

    # Figure/axes
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.set_aspect('equal')
    ax.axis('off')

    # Paths
    ax.plot(x_R, y_R, 'b--', lw=1.5, label="Path of $P_R$")
    ax.plot(x_r, y_r, 'r--', lw=1.5, label="Path of $P_r$")
    ax.plot(x_line, y_line, 'g--', lw=1.2, label="Center line")

    # Vertical black lines at start and end (center to top of large circle)
    ax.plot([0, 0], [R, R + R], 'k', lw=1)
    ax.plot([2 * np.pi * R, 2 * np.pi * R], [R, R + R], 'k', lw=1)

    # Circles at start (x=0) and end (x=2πR)
    left_large  = plt.Circle((0.0, R), R, edgecolor='blue', fill=False, lw=1.5)
    left_small  = plt.Circle((0.0, R), r, edgecolor='red',  fill=False, lw=1.5)
    right_large = plt.Circle((2 * np.pi * R, R), R, edgecolor='blue', fill=False, lw=1.5)
    right_small = plt.Circle((2 * np.pi * R, R), r, edgecolor='red',  fill=False, lw=1.5)
    for c in (left_large, left_small, right_large, right_small):
        ax.add_patch(c)

    # Markers and labels: top points on each circle at start/end
    PR_left  = (0.0, R + R)
    Pr_left  = (0.0, R + r)
    PR_right = (2 * np.pi * R, R + R)
    Pr_right = (2 * np.pi * R, R + r)

    ax.plot(*PR_left,  'bo', markersize=6, mfc='white')
    ax.plot(*Pr_left,  'ro', markersize=6, mfc='white')
    ax.plot(*PR_right, 'bo', markersize=6, mfc='white')
    ax.plot(*Pr_right, 'ro', markersize=6, mfc='white')

    ax.text(PR_left[0]  - 0.2, PR_left[1]  + 0.2, r"$P_R$", fontsize=12, color='blue')
    ax.text(Pr_left[0]  - 0.2, Pr_left[1]  + 0.2, r"$P_r$", fontsize=12, color='red')
    ax.text(PR_right[0] + 0.1, PR_right[1] + 0.2, r"$P_R$", fontsize=12, color='blue')
    ax.text(Pr_right[0] + 0.1, Pr_right[1] + 0.2, r"$P_r$", fontsize=12, color='red')

    # Ground line
    x_pad = max(R, r) * 0.8
    ax.plot([-x_pad, 2 * np.pi * R + x_pad], [0, 0], color='peru', lw=3)

    # Robust limits: include full circles and labels for any R, r
    pad_y = max(R, r) * 0.3
    y_min = min(0.0, R - max(R, r)) - pad_y
    y_max = R + max(R, r) + pad_y
    x_min = -R - x_pad
    x_max = 2 * np.pi * R + R + x_pad

    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)


    return fig


def animate_aristotle_wheel(R=2.0, r=1.0, frames=300, interval=30, show_trails=True):
    """
    Animate Aristotle's Wheel Paradox: two concentric circles of radii R and r
    roll without slipping over a distance 2πR. Points P_R (a=R) and P_r (a=r)
    trace trochoids. Returns a Matplotlib animation.
    """
    # Parameter over one full revolution
    theta = np.linspace(0.0, 2*np.pi, frames)
    xR_path, yR_path, xr_path, yr_path = aristotle_trajectories(theta, R, r)
    # Figure and axes
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.set_aspect('equal')
    ax.axis('off')
    # Static floor and center line
    x_total = 2*np.pi*R
    pad_x = max(R, r)*0.8
    ax.plot([-pad_x, x_total + pad_x], [0, 0], color='peru', lw=3)   # floor
    ax.plot([0, x_total], [R, R], 'g--', lw=1.2)                     # center line y=R
    # Static end markers: vertical lines at start and end
    ax.plot([0, 0], [R, R+R], 'k', lw=1)
    ax.plot([x_total, x_total], [R, R+R], 'k', lw=1)
    # Dynamic patches: rolling concentric circles (share same center)
    big = Circle((0, R), R, fill=False, lw=1.8, ec='blue')
    small = Circle((0, R), r, fill=False, lw=1.8, ec='red')
    ax.add_patch(big)
    ax.add_patch(small)
    # Moving points P_R and P_r
    PR_dot, = ax.plot([], [], 'o', ms=6, mfc='white', mec='blue')
    Pr_dot, = ax.plot([], [], 'o', ms=6, mfc='white', mec='red')
    # Labels near points
    PR_lbl = ax.text(0, 0, r"$P_R$", fontsize=12, color='blue', ha='left', va='bottom')
    Pr_lbl = ax.text(0, 0, r"$P_r$", fontsize=12, color='red', ha='left', va='bottom')
    # Optional trails
    PR_trail, = ax.plot([], [], 'b--', lw=1.2) if show_trails else (None,)
    Pr_trail, = ax.plot([], [], 'r--', lw=1.2) if show_trails else (None,)
    # Robust limits (avoid clipping for any R, r)
    pad_y = max(R, r)*0.35
    y_min = min(0.0, R - max(R, r)) - pad_y
    y_max = R + max(R, r) + pad_y
    x_min = -R - pad_x
    x_max = x_total + R + pad_x
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    # Animation update
    def update(i):
        th = theta[i]
        # Rolling center (translation only; rotation is encoded in trochoid points)
        center_x = R*th
        center_y = R
        big.center = (center_x, center_y)
        small.center = (center_x, center_y)
        # Current P_R and P_r
        xR, yR = xR_path[i], yR_path[i]
        xr, yr = xr_path[i], yr_path[i]
        PR_dot.set_data([xR], [yR])
        Pr_dot.set_data([xr], [yr])
        PR_lbl.set_position((xR + 0.08*R, yR + 0.08*R))
        Pr_lbl.set_position((xr + 0.08*R, yr + 0.08*R))
        # Update trails
        artists = [big, small, PR_dot, Pr_dot, PR_lbl, Pr_lbl]
        if show_trails:
            PR_trail.set_data(xR_path[:i+1], yR_path[:i+1])
            Pr_trail.set_data(xr_path[:i+1], yr_path[:i+1])
            artists += [PR_trail, Pr_trail]
        return artists
    anim = FuncAnimation(fig, update, frames=frames, interval=interval, blit=True)
    return anim


def plot_coordinate_diagram(R=3.0, r=2.0, theta_deg=30.0):
    """Construct the coordinate-decomposition diagram (Figure 4)."""
    rotation_count(R, r)
    theta = np.deg2rad(theta_deg)
    alpha = R/r * theta
    C = (R+r)*np.array([np.cos(theta), np.sin(theta)])
    Q = R*np.array([np.cos(theta), np.sin(theta)])
    B = np.array(epicycloid(theta, R, r))
    A = np.array([C[0], B[1]])
    fig, ax = plt.subplots(figsize=(8, 5.6))
    ink, blue = '#17394c', '#147ca0'
    ax.add_patch(Circle((0, 0), R, fill=False, ec=ink, lw=1.5))
    ax.add_patch(Circle(C, r, fill=False, ec=ink, lw=1.5))
    ax.axhline(0, color='0.25', lw=1)
    ax.axvline(0, color='0.25', lw=1)
    ax.axhline(C[1], color='0.4', ls='--', lw=.7)
    ax.axvline(C[0], color='0.4', ls='--', lw=.7)
    for P, S in [(np.zeros(2), C), (C, B), (C, A), (A, B)]:
        ax.plot([P[0], S[0]], [P[1], S[1]], color=blue, lw=1.6)
    for point, label, offset in [
        ((0,0), r'$O_R$', (-.35,-.35)), (C,r'$O_r$',(.1,.16)),
        (Q,r'$Q$',(-.32,.12)), (B,r'$B$',(-.36,.06)),
        (A,r'$A$',(.12,.03)), ((R,0),r'$P$',(.1,-.25)),
    ]:
        ax.plot(*point, 'o', ms=5, color=blue)
        ax.text(point[0]+offset[0], point[1]+offset[1], label, fontsize=13)
    ax.text(*(.48*Q+[-.12,.16]), r'$R$', fontsize=13)
    ax.text(*((C+B)/2+[-.20,.12]), r'$r$', fontsize=13)
    ax.add_patch(Arc((0,0), 1.5,1.5, theta1=0,theta2=theta_deg,color=blue))
    ax.text(.85,.07,r'$\theta$',fontsize=12)
    ax.add_patch(Arc(C, .9,.9,theta1=180+theta_deg,
                     theta2=180+np.rad2deg(theta+alpha),color=blue))
    ax.text(C[0]-.75,C[1]-.48,r'$\alpha$',fontsize=12)
    ax.text(C[0]+.18,(A[1]+C[1])/2,r'$r\sin(\theta+\alpha)$',fontsize=11)
    ax.text((A[0]+B[0])/2,-.45,r'$r\cos(\theta+\alpha)$',fontsize=11,ha='center')
    ax.annotate('', xy=(C[0],-1.3), xytext=(0,-1.3),
                arrowprops={'arrowstyle':'<->','color':blue})
    ax.text(C[0]/2,-1.18,r'$(R+r)\cos\theta$',ha='center',fontsize=12)
    ax.annotate('', xy=(-R-.45,C[1]), xytext=(-R-.45,0),
                arrowprops={'arrowstyle':'<->','color':blue})
    ax.text(-R-.58,C[1]/2,r'$(R+r)\sin\theta$',ha='right',va='center',fontsize=11)
    ax.text(C[0]+r+.58,.10,r'$x$',fontsize=12)
    ax.text(.12,C[1]+r+.13,r'$y$',fontsize=12)
    ax.set_xlim(-R-2.4,C[0]+r+1.0)
    ax.set_ylim(-R-.35,C[1]+r+.4)
    ax.set_aspect('equal')
    ax.axis('off')
    return fig


def _roulette_axes(R, r, internal):
    rotation_count(R, r, internal=internal)
    fig, ax = plt.subplots(figsize=(6, 6))
    limit = (R if internal else R+2*r)*1.10
    ax.set(xlim=(-limit,limit),ylim=(-limit,limit),aspect='equal',
           xlabel='$x$',ylabel='$y$')
    ax.grid(alpha=.2)
    ax.axhline(0,color='0.45',lw=.8)
    ax.axvline(0,color='0.45',lw=.8)
    ax.add_patch(Circle((0,0),R,fill=False,ec='#245bba',lw=1.8))
    ax.set_title('Hypocycloid' if internal else 'Epicycloid')
    return fig, ax


def plot_roulette(R=3.0, r=1.0, *, internal=False):
    """Plot a full circuit of the rolling centre and the traced point."""
    fig, ax = _roulette_axes(R,r,internal)
    t = np.linspace(0,2*np.pi,2000)
    x,y = (hypocycloid if internal else epicycloid)(t,R,r)
    ax.add_patch(Circle((R-r if internal else R+r,0),r,fill=False,ec='black',lw=1.6))
    ax.plot(x,y,color='#c23b35',lw=1.7)
    ax.plot(R,0,'o',color='#c23b35',ms=5)
    return fig


def plot_roulette_panel(ratios, *, internal=False):
    """Plot rational examples over their exact minimal orbital period."""
    fig, axes = plt.subplots(2,4,figsize=(12,6.7),layout='constrained')
    curve = hypocycloid if internal else epicycloid
    names = {1:'cardioid',2:'nephroid',3:'deltoid',4:'astroid'}
    for ax,k in zip(axes.flat,ratios,strict=True):
        # The listed decimal ratios are intended as exact rational numbers.
        fraction = Fraction(str(k))
        turns = fraction.denominator
        points = max(4000,200*int(fraction.numerator))
        t = np.linspace(0, 2*np.pi*turns, points)
        x,y = curve(t,float(k),1.0)
        ax.plot(x,y,color='#19384c',lw=1.15)
        ax.axhline(0,color='0.65',ls='--',lw=.5)
        ax.axvline(0,color='0.65',ls='--',lw=.5)
        lim = (k if internal else k+2)*1.06
        ax.set(xlim=(-lim,lim),ylim=(-lim,lim),aspect='equal',xticks=[],yticks=[])
        name = names.get(k) if (internal and k in [3,4]) or (not internal and k in [1,2]) else None
        ax.set_title(f'$R/r={k}$'+(f'  ({name})' if name else ''),fontsize=10)
    return fig


def animate_roulette(R=3.0, r=1.0, *, internal=False, frames=144, interval=1000/24):
    """Animate one orbit, with rolling-circle centre and material-point trail."""
    fig, ax = _roulette_axes(R,r,internal)
    t = np.linspace(0,2*np.pi,frames)
    x,y = (hypocycloid if internal else epicycloid)(t,R,r)
    d = R-r if internal else R+r
    disk = Circle((d,0),r,fill=False,ec='black',lw=1.4)
    ax.add_patch(disk)
    point, = ax.plot([],[],'o',color='#c23b35',ms=5)
    trail, = ax.plot([],[],color='#c23b35',lw=1.7)
    spoke, = ax.plot([],[],color='#69727b',lw=1)
    def update(i):
        cx,cy = d*np.cos(t[i]),d*np.sin(t[i])
        disk.center = (cx,cy)
        point.set_data([x[i]],[y[i]])
        trail.set_data(x[:i+1],y[:i+1])
        spoke.set_data([cx,x[i]],[cy,y[i]])
        return disk,point,trail,spoke
    return FuncAnimation(fig,update,frames=frames,interval=interval,blit=True)
