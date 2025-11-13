import os
import random
import streamlit as st
import plotly.graph_objects as go
from algorithms.closest_pair import closest_pair
from algorithms.integer_multiplication import karatsuba_with_steps
from utils.file_loader import load_points, load_integers

st.set_page_config(page_title="Divide & Conquer Visualizer", layout="wide")
st.title("🧮 Divide and Conquer Algorithm Visualizer")

option = st.sidebar.radio(
    "Choose Algorithm",
    ["Closest Pair of Points", "Integer Multiplication (Karatsuba)", "Generate Data"]
)

# Plotly config: remove zoom tools and make static
PLOTLY_CONFIG = {
    "displayModeBar": False,
    "staticPlot": True,
    "scrollZoom": False
}


# ----------------------------
# Visualization helpers
# ----------------------------
def visualize_closest_pair_step(step, global_x_range, global_y_range):
    """
    Create a fresh Plotly figure for the closest pair visualization.
    Uses fixed ranges to prevent any zooming or shifting artifacts.
    """
    # Create completely fresh figure - no reuse
    fig = go.Figure()
    
    # Safety check for ranges
    if global_x_range is None or global_y_range is None:
        if step.points:
            x_coords = [p[0] for p in step.points]
            y_coords = [p[1] for p in step.points]
            global_x_range = [min(x_coords) - 1, max(x_coords) + 1]
            global_y_range = [min(y_coords) - 1, max(y_coords) + 1]
        else:
            global_x_range = [0, 10]
            global_y_range = [0, 10]
    
    # Extract coordinates once to avoid repeated list comprehensions
    all_x = [p[0] for p in step.points]
    all_y = [p[1] for p in step.points]
    
    # Layer 1: All points (background)
    fig.add_trace(go.Scatter(
        x=all_x,
        y=all_y,
        mode='markers',
        name='All Points',
        marker=dict(
            color='lightgray',
            size=6,
            line=dict(width=0)
        ),
        hovertemplate='(%{x:.2f}, %{y:.2f})<extra></extra>',
        showlegend=True
    ))
    
    # Layer 2: Current subset (if exists)
    if step.current_subset:
        subset_x = [p[0] for p in step.current_subset]
        subset_y = [p[1] for p in step.current_subset]
        fig.add_trace(go.Scatter(
            x=subset_x,
            y=subset_y,
            mode='markers',
            name='Current Subset',
            marker=dict(
                color='blue',
                size=8,
                line=dict(width=1, color='darkblue')
            ),
            hovertemplate='Subset: (%{x:.2f}, %{y:.2f})<extra></extra>',
            showlegend=True
        ))
    
    # Layer 3: Strip points (if exists)
    if step.strip_points:
        strip_x = [p[0] for p in step.strip_points]
        strip_y = [p[1] for p in step.strip_points]
        fig.add_trace(go.Scatter(
            x=strip_x,
            y=strip_y,
            mode='markers',
            name='Strip Points',
            marker=dict(
                color='gold',
                size=8,
                line=dict(width=1, color='orange')
            ),
            hovertemplate='Strip: (%{x:.2f}, %{y:.2f})<extra></extra>',
            showlegend=True
        ))
    
    # Layer 4: Best pair line and points (if exists)
    if step.best_pair:
        p1, p2 = step.best_pair
        fig.add_trace(go.Scatter(
            x=[p1[0], p2[0]],
            y=[p1[1], p2[1]],
            mode='lines+markers',
            name=f'Best Pair (d={step.best_distance:.4f})',
            line=dict(color='red', width=2),
            marker=dict(
                color='red',
                size=10,
                line=dict(width=2, color='darkred')
            ),
            hovertemplate='Best: (%{x:.2f}, %{y:.2f})<extra></extra>',
            showlegend=True
        ))
    
    # Layer 5: Split line (if exists)
    if step.split_x is not None:
        fig.add_vline(
            x=step.split_x,
            line=dict(color='green', dash='dash', width=2),
            annotation=dict(
                text="Split Line",
                textangle=0,
                yshift=10
            )
        )
    
    # Critical: Set layout with FIXED ranges and disable all interactions
    fig.update_layout(
        title=dict(
            text=step.description,
            x=0.5,
            xanchor='center'
        ),
        template="plotly_white",
        showlegend=True,
        legend=dict(
            orientation="v",
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=0.01
        ),
        width=900,
        height=600,
        autosize=False,
        xaxis=dict(
            range=global_x_range,
            fixedrange=True,
            title="X",
            constrain='domain',
            scaleanchor=None  # Prevent axis linking
        ),
        yaxis=dict(
            range=global_y_range,
            fixedrange=True,
            title="Y",
            constrain='domain',
            scaleanchor=None  # Prevent axis linking
        ),
        margin=dict(l=60, r=40, t=80, b=60),
        hovermode='closest',
        dragmode=False  # Disable dragging
    )
    
    return fig


def visualize_karatsuba_step(step, max_depth, positions_by_depth):
    """
    Create a fresh Plotly figure for Karatsuba visualization.
    Uses pre-calculated stable positions to prevent node movement.
    """
    # Create completely fresh figure
    fig = go.Figure()
    
    # Get stable position for this step
    step_pos = getattr(step, "pos", 0)
    if step.depth in positions_by_depth and step_pos in positions_by_depth[step.depth]:
        x_pos, y_pos = positions_by_depth[step.depth][step_pos]
    else:
        # Fallback positioning
        x_pos = step.depth * 1.8
        y_pos = max_depth - step.depth
    
    def add_node(x, y, text, color='lightblue', size=48):
        """Helper to add a node with consistent styling."""
        fig.add_trace(go.Scatter(
            x=[x],
            y=[y],
            mode='markers+text',
            marker=dict(
                size=size,
                color=color,
                line=dict(color='black', width=1.5),
                symbol='circle'
            ),
            text=text,
            textposition='middle center',
            textfont=dict(size=10, color='black'),
            hovertemplate=f'{text}<extra></extra>',
            showlegend=False
        ))
    
    # Main node: multiplication operation
    main_text = f"{step.x} × {step.y}"
    if getattr(step, "result", None) is not None:
        main_text += f"<br>= {step.result}"
    
    add_node(x_pos, y_pos, main_text, color='lightgreen', size=52)
    
    # Split details node (if available)
    if getattr(step, "high_x", None) is not None:
        split_text = f"{step.high_x} | {step.low_x}<br>{step.high_y} | {step.low_y}"
        add_node(x_pos + 0.65, y_pos - 0.4, split_text, color='lightyellow', size=38)
    
    # Calculate fixed axis ranges with padding
    x_range = [-1, max_depth * 2 + 2]
    y_range = [-2, max_depth + 2]
    
    # Critical: Set layout with FIXED ranges
    fig.update_layout(
        title=dict(
            text=step.description,
            x=0.5,
            xanchor='center'
        ),
        showlegend=False,
        plot_bgcolor='white',
        width=900,
        height=420,
        autosize=False,
        xaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False,
            range=x_range,
            fixedrange=True,
            constrain='domain',
            scaleanchor=None
        ),
        yaxis=dict(
            showgrid=False,
            zeroline=False,
            showticklabels=False,
            range=y_range,
            fixedrange=True,
            constrain='domain',
            scaleanchor=None
        ),
        margin=dict(l=20, r=20, t=80, b=20),
        hovermode='closest',
        dragmode=False
    )
    
    return fig


# ----------------------------
# Closest Pair page
# ----------------------------
def closest_pair_page():
    st.sidebar.markdown("### Visualization Controls")
    
    folder = "data/closest_pair"
    if not os.path.exists(folder):
        st.error(f"Data folder '{folder}' not found!")
        return
    
    files = sorted([f for f in os.listdir(folder) if f.endswith(".txt")])
    if not files:
        st.warning(f"No files found in '{folder}'")
        return
    
    file_choice = st.selectbox("📂 Select Input File", files, key="closest_file_select")
    
    # Reset state when file changes
    if st.session_state.get("closest_cached_file") != file_choice:
        st.session_state["closest_cached_file"] = file_choice
        st.session_state["closest_pair_steps"] = None
        st.session_state["closest_pair_step_idx"] = 0
        st.session_state["closest_pair_x_range"] = None
        st.session_state["closest_pair_y_range"] = None
    
    if st.button("Run Algorithm", key="run_closest"):
        points = load_points(os.path.join(folder, file_choice))
        if not points:
            st.error("No points loaded from file.")
            return
        
        st.success(f"Loaded {len(points)} points. Running divide and conquer...")
        
        # Run algorithm
        p_pair, dist, steps = closest_pair(points)
        
        # Calculate global ranges ONCE for all steps
        all_x = [p[0] for p in points]
        all_y = [p[1] for p in points]
        x_padding = (max(all_x) - min(all_x)) * 0.1 or 1
        y_padding = (max(all_y) - min(all_y)) * 0.1 or 1
        
        st.session_state["closest_pair_x_range"] = [min(all_x) - x_padding, max(all_x) + x_padding]
        st.session_state["closest_pair_y_range"] = [min(all_y) - y_padding, max(all_y) + y_padding]
        st.session_state["closest_pair_steps"] = steps
        st.session_state["closest_pair_step_idx"] = 0
    
    steps = st.session_state.get("closest_pair_steps")
    if steps:
        max_idx = len(steps) - 1
        
        # Navigation callbacks
        def prev_step():
            current = st.session_state.get("closest_pair_step_idx", 0)
            st.session_state["closest_pair_step_idx"] = max(0, current - 1)
        
        def next_step():
            current = st.session_state.get("closest_pair_step_idx", 0)
            st.session_state["closest_pair_step_idx"] = min(max_idx, current + 1)
        
        # Navigation UI
        col_slider, col_btns = st.columns([0.75, 0.25])
        
        with col_btns:
            st.markdown("###")
            col_prev, col_next = st.columns(2)
            with col_prev:
                st.button("◀ Prev", on_click=prev_step, key="closest_prev", use_container_width=True)
            with col_next:
                st.button("Next ▶", on_click=next_step, key="closest_next", use_container_width=True)
        
        with col_slider:
            # Slider directly controls step_idx
            current_idx = st.session_state.get("closest_pair_step_idx", 0)
            new_idx = st.slider(
                "Step",
                0,
                max_idx,
                value=current_idx,
                key="closest_slider"
            )
            st.session_state["closest_pair_step_idx"] = new_idx
        
        # Get current step
        current_step = steps[st.session_state["closest_pair_step_idx"]]
        
        # Display visualization and details
        col1, col2 = st.columns([2, 1])
        
        with col1:
            fig = visualize_closest_pair_step(
                current_step,
                st.session_state["closest_pair_x_range"],
                st.session_state["closest_pair_y_range"]
            )
            st.plotly_chart(fig, use_container_width=False, config=PLOTLY_CONFIG, key=f"closest_plot_{st.session_state['closest_pair_step_idx']}")
        
        with col2:
            st.markdown("### Step Details")
            st.markdown(f"**Step:** {st.session_state['closest_pair_step_idx'] + 1} / {len(steps)}")
            st.markdown(f"**Depth:** {current_step.depth}")
            st.markdown(f"**Description:** {current_step.description}")
            if current_step.best_pair:
                st.markdown(f"**Current Best Distance:** {current_step.best_distance:.6f}")


# ----------------------------
# Karatsuba page
# ----------------------------
def karatsuba_page():
    st.sidebar.markdown("### Calculation Controls")
    
    folder = "data/integer_multiplication"
    if not os.path.exists(folder):
        st.error(f"Data folder '{folder}' not found!")
        return
    
    files = sorted([f for f in os.listdir(folder) if f.endswith(".txt")])
    if not files:
        st.warning(f"No files found in '{folder}'")
        return
    
    file_choice = st.selectbox("📂 Select Input File", files, key="karatsuba_file_select")
    
    # Reset state when file changes
    if st.session_state.get("karatsuba_cached_file") != file_choice:
        st.session_state["karatsuba_cached_file"] = file_choice
        st.session_state["karatsuba_result"] = None
        st.session_state["karatsuba_inputs"] = None
    
    if st.button("Calculate Result", key="run_karatsuba"):
        a, b = load_integers(os.path.join(folder, file_choice))
        if a is None or b is None:
            st.error("Could not load integers from file.")
            return
        
        with st.spinner("Running Karatsuba multiplication..."):
            result, _ = karatsuba_with_steps(a, b)
        
        st.session_state["karatsuba_result"] = result
        st.session_state["karatsuba_inputs"] = (a, b)
        st.success("Calculation complete!")
    
    # Display result if available
    if st.session_state.get("karatsuba_result") is not None:
        a, b = st.session_state["karatsuba_inputs"]
        result = st.session_state["karatsuba_result"]
        
        st.markdown("---")
        st.markdown("### Multiplication Result")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("#### Input Numbers")
            st.code(f"A = {a}", language=None)
            st.code(f"B = {b}", language=None)
        
        with col2:
            st.markdown("#### Result")
            st.code(f"A × B = {result}", language=None)
        
        # Show some statistics
        st.markdown("---")
        st.markdown("### Statistics")
        col_a, col_b, col_res = st.columns(3)
        
        with col_a:
            st.metric("Digits in A", len(str(a)))
        with col_b:
            st.metric("Digits in B", len(str(b)))
        with col_res:
            st.metric("Digits in Result", len(str(result)))


# ----------------------------
# Generate Data page
# ----------------------------
def generate_data_page():
    st.sidebar.markdown("### Data Generation Options")
    
    # Main content
    st.markdown("""
    ## 📊 Generate Test Data
    
    Create synthetic datasets for testing the divide and conquer algorithms.
    Choose the algorithm type and customize the generation parameters.
    """)
    
    # Algorithm selection
    data_type = st.radio(
        "Select Data Type",
        ["Closest Pair of Points", "Integer Multiplication"],
        horizontal=True
    )
    
    st.markdown("---")
    
    if data_type == "Closest Pair of Points":
        generate_closest_pair_ui()
    else:
        generate_integer_multiplication_ui()


def generate_closest_pair_ui():
    st.markdown("### 🎯 Generate Point Data")
    
    st.markdown("""
    Generate random 2D points for the closest pair algorithm.
    Points will be distributed uniformly within the specified coordinate range.
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Generation Parameters")
        
        num_files = st.number_input(
            "Number of Files to Generate",
            min_value=1,
            max_value=50,
            value=10,
            help="How many separate data files to create"
        )
        
        base_points = st.number_input(
            "Base Number of Points",
            min_value=10,
            max_value=10000,
            value=100,
            help="Starting number of points (increases for each file)"
        )
        
        increment = st.number_input(
            "Point Increment per File",
            min_value=1,
            max_value=1000,
            value=10,
            help="How many additional points each successive file should have"
        )
    
    with col2:
        st.markdown("#### Coordinate Range")
        
        x_min = st.number_input("X Min", value=0.0)
        x_max = st.number_input("X Max", value=1000.0)
        y_min = st.number_input("Y Min", value=0.0)
        y_max = st.number_input("Y Max", value=1000.0)
        
        if x_max <= x_min or y_max <= y_min:
            st.error("⚠️ Max values must be greater than min values!")
    
    # Preview
    st.markdown("---")
    st.markdown("### 📋 Preview")
    
    preview_col1, preview_col2, preview_col3 = st.columns(3)
    
    with preview_col1:
        st.metric("Total Files", num_files)
    with preview_col2:
        st.metric("Points in First File", base_points)
    with preview_col3:
        last_file_points = base_points + (num_files - 1) * increment
        st.metric("Points in Last File", last_file_points)
    
    st.info(f"📁 Files will be saved to: `data/closest_pair/points_1.txt` to `points_{num_files}.txt`")
    
    # Generate button
    if st.button("🚀 Generate Data Files", type="primary", use_container_width=True):
        if x_max <= x_min or y_max <= y_min:
            st.error("Please fix the coordinate ranges first!")
            return
        
        output_dir = "data/closest_pair"
        os.makedirs(output_dir, exist_ok=True)
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i in range(1, num_files + 1):
            count = base_points + (i - 1) * increment
            path = os.path.join(output_dir, f"points_{i}.txt")
            
            with open(path, "w") as f:
                for _ in range(count):
                    x = random.uniform(x_min, x_max)
                    y = random.uniform(y_min, y_max)
                    f.write(f"{x:.6f} {y:.6f}\n")
            
            progress_bar.progress(i / num_files)
            status_text.text(f"Generated {path} ({count} points)")
        
        st.success(f"✅ Successfully generated {num_files} files!")
        st.balloons()


def generate_integer_multiplication_ui():
    st.markdown("### 🔢 Generate Integer Data")
    
    st.markdown("""
    Generate random large integers for the Karatsuba multiplication algorithm.
    Each file will contain two integers of the specified digit length.
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### Generation Parameters")
        
        num_files = st.number_input(
            "Number of Files to Generate",
            min_value=1,
            max_value=50,
            value=10,
            help="How many separate data files to create"
        )
        
        base_digits = st.number_input(
            "Base Number of Digits",
            min_value=1,
            max_value=1000,
            value=20,
            help="Starting number of digits (increases for each file)"
        )
        
        increment = st.number_input(
            "Digit Increment per File",
            min_value=1,
            max_value=100,
            value=10,
            help="How many additional digits each successive file should have"
        )
    
    with col2:
        st.markdown("#### Number Type")
        
        allow_leading_zero = st.checkbox(
            "Allow Leading Zeros",
            value=False,
            help="If unchecked, first digit will always be 1-9"
        )
        
        st.markdown("#### Preview Sample")
        sample_digits = st.slider("Sample Digit Count", 5, 50, 10)
        
        if allow_leading_zero:
            sample_num = ''.join(str(random.randint(0, 9)) for _ in range(sample_digits))
        else:
            sample_num = str(random.randint(1, 9)) + ''.join(str(random.randint(0, 9)) for _ in range(sample_digits - 1))
        
        st.code(sample_num, language=None)
    
    # Preview
    st.markdown("---")
    st.markdown("### 📋 Preview")
    
    preview_col1, preview_col2, preview_col3 = st.columns(3)
    
    with preview_col1:
        st.metric("Total Files", num_files)
    with preview_col2:
        st.metric("Digits in First File", base_digits)
    with preview_col3:
        last_file_digits = base_digits + (num_files - 1) * increment
        st.metric("Digits in Last File", last_file_digits)
    
    st.info(f"📁 Files will be saved to: `data/integer_multiplication/nums_1.txt` to `nums_{num_files}.txt`")
    
    # Generate button
    if st.button("🚀 Generate Data Files", type="primary", use_container_width=True):
        output_dir = "data/integer_multiplication"
        os.makedirs(output_dir, exist_ok=True)
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i in range(1, num_files + 1):
            digits = base_digits + (i - 1) * increment
            path = os.path.join(output_dir, f"nums_{i}.txt")
            
            # Generate two numbers
            if allow_leading_zero:
                num1 = ''.join(str(random.randint(0, 9)) for _ in range(digits))
                num2 = ''.join(str(random.randint(0, 9)) for _ in range(digits))
            else:
                num1 = str(random.randint(1, 9)) + ''.join(str(random.randint(0, 9)) for _ in range(digits - 1))
                num2 = str(random.randint(1, 9)) + ''.join(str(random.randint(0, 9)) for _ in range(digits - 1))
            
            with open(path, "w") as f:
                f.write(f"{num1}\n{num2}\n")
            
            progress_bar.progress(i / num_files)
            status_text.text(f"Generated {path} ({digits} digits)")
        
        st.success(f"✅ Successfully generated {num_files} files!")
        st.balloons()


# Entry point
if option.startswith("Closest"):
    closest_pair_page()
elif option.startswith("Integer"):
    karatsuba_page()
elif option.startswith("Generate"):
    generate_data_page()