
import os

from flask import Flask, render_template, request
from graph import generate_graph

# ReportLab imports
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak
)

app = Flask(__name__)


# ==========================================
# PDF REPORT GENERATION
# ==========================================

def generate_pdf_report(
    processes,
    resources,
    total,
    allocation,
    request_matrix,
    available,
    finish_order,
    deadlocked,
    graph_file
):

    # Create report directory
    report_dir = os.path.join(
        app.root_path, "static", "reports"
    )

    os.makedirs(report_dir, exist_ok=True)

    pdf_path = os.path.join(
        report_dir, "deadlock_detection_report.pdf"
    )

    # Create PDF
    pdf = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    elements = []

    # --------------------------------------
    # TITLE
    # --------------------------------------

    elements.append(
        Paragraph(
            "DEADLOCK DETECTION SYSTEM",
            styles["Title"]
        )
    )

    elements.append(Spacer(1, 10))

    elements.append(
        Paragraph(
            "Deadlock Detection Analysis Report",
            styles["Heading2"]
        )
    )

    elements.append(Spacer(1, 20))

    # --------------------------------------
    # PROCESS AND RESOURCE DETAILS
    # --------------------------------------

    elements.append(
        Paragraph(
            "1. Process and Resource Details",
            styles["Heading2"]
        )
    )

    elements.append(
        Paragraph(
            "Processes: " + ", ".join(processes),
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 8))

    elements.append(
        Paragraph(
            "Resources: " + ", ".join(resources),
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 12))

    # Total resource instances
    total_data = [
        ["Resource", "Total Instances", "Available Instances"]
    ]

    for j, resource in enumerate(resources):
        total_data.append([
            resource,
            str(total[j]),
            str(available[j])
        ])

    total_table = Table(
        total_data,
        repeatRows=1
    )

    total_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.navy),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 1, colors.grey),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 7)
        ])
    )

    elements.append(total_table)
    elements.append(Spacer(1, 18))

    # --------------------------------------
    # RESOURCE ALLOCATION MATRIX
    # --------------------------------------

    elements.append(
        Paragraph(
            "2. Resource Allocation Matrix",
            styles["Heading2"]
        )
    )

    allocation_data = [
        ["Process"] + resources
    ]

    for i, process in enumerate(processes):
        allocation_data.append(
            [process] + allocation[i]
        )

    allocation_table = Table(
        allocation_data,
        repeatRows=1
    )

    allocation_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.navy),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 1, colors.grey),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 7)
        ])
    )

    elements.append(allocation_table)
    elements.append(Spacer(1, 18))

    # --------------------------------------
    # RESOURCE REQUEST MATRIX
    # --------------------------------------

    elements.append(
        Paragraph(
            "3. Resource Request Matrix",
            styles["Heading2"]
        )
    )

    request_data = [
        ["Process"] + resources
    ]

    for i, process in enumerate(processes):
        request_data.append(
            [process] + request_matrix[i]
        )

    request_table = Table(
        request_data,
        repeatRows=1
    )

    request_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.navy),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 1, colors.grey),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 7)
        ])
    )

    elements.append(request_table)
    elements.append(Spacer(1, 18))

    # --------------------------------------
    # AVAILABLE RESOURCES
    # --------------------------------------

    elements.append(
        Paragraph(
            "4. Available Resources",
            styles["Heading2"]
        )
    )

    available_data = [
        ["Resource", "Available Instances"]
    ]

    for j, resource in enumerate(resources):
        available_data.append([
            resource,
            str(available[j])
        ])

    available_table = Table(
        available_data,
        repeatRows=1
    )

    available_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.navy),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 1, colors.grey),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 7)
        ])
    )

    elements.append(available_table)
    elements.append(Spacer(1, 18))

    # --------------------------------------
    # DEADLOCK DETECTION RESULT
    # --------------------------------------

    elements.append(
        Paragraph(
            "5. Deadlock Detection Result",
            styles["Heading2"]
        )
    )

    if deadlocked:

        elements.append(
            Paragraph(
                "<font color='red'><b>"
                "DEADLOCK DETECTED!"
                "</b></font>",
                styles["Normal"]
            )
        )

        elements.append(Spacer(1, 8))

        elements.append(
            Paragraph(
                "Affected Processes: "
                + ", ".join(deadlocked),
                styles["Normal"]
            )
        )

        elements.append(Spacer(1, 8))

        elements.append(
            Paragraph(
                "The outstanding resource requests of these "
                "processes cannot be satisfied using the "
                "currently available resources. Therefore, "
                "they remain unfinished.",
                styles["Normal"]
            )
        )

        elements.append(Spacer(1, 12))

        # Recovery Actions
        elements.append(
            Paragraph(
                "6. Suggested Recovery Actions",
                styles["Heading2"]
            )
        )

        recovery_actions = [
            "<b>Process Termination:</b> Select an affected "
            "process for termination according to system priority.",

            "<b>Resource Release:</b> Release resources held "
            "by the selected process.",

            "<b>Resource Reallocation:</b> Allocate released "
            "resources to waiting processes.",

            "<b>Process Restart:</b> Restart the terminated "
            "process when sufficient resources become available.",

            "<b>Deadlock Prevention:</b> Use resource allocation "
            "policies to reduce future deadlocks."
        ]

        for i, action in enumerate(recovery_actions, 1):

            elements.append(
                Paragraph(
                    f"{i}. {action}",
                    styles["Normal"]
                )
            )

            elements.append(Spacer(1, 5))

    else:

        elements.append(
            Paragraph(
                "<font color='green'><b>"
                "NO DEADLOCK DETECTED!"
                "</b></font>",
                styles["Normal"]
            )
        )

        elements.append(Spacer(1, 8))

        elements.append(
            Paragraph(
                "All processes can complete successfully "
                "in the calculated execution order. "
                "No deadlock recovery action is required.",
                styles["Normal"]
            )
        )

    elements.append(Spacer(1, 18))

    # --------------------------------------
    # PROCESS COMPLETION ORDER
    # --------------------------------------

    elements.append(
        Paragraph(
            "7. Process Completion Order",
            styles["Heading2"]
        )
    )

    if finish_order:

        order_text = " -> ".join(finish_order)

    else:

        order_text = "No process completed."

    elements.append(
        Paragraph(
            order_text,
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 20))

    # --------------------------------------
    # RESOURCE ALLOCATION GRAPH
    # --------------------------------------

    elements.append(PageBreak())

    elements.append(
        Paragraph(
            "8. Resource Allocation Graph",
            styles["Heading2"]
        )
    )

    elements.append(Spacer(1, 15))

    graph_path = os.path.join(
        app.root_path,
        "static",
        graph_file
    )

    if os.path.exists(graph_path):

        graph = Image(graph_path)

        # Maintain image aspect ratio
        max_width = 6.5 * inch
        max_height = 8 * inch

        scale = min(
            max_width / graph.imageWidth,
            max_height / graph.imageHeight
        )

        graph.drawWidth = graph.imageWidth * scale
        graph.drawHeight = graph.imageHeight * scale

        elements.append(graph)

    else:

        elements.append(
            Paragraph(
                "Resource Allocation Graph is unavailable.",
                styles["Normal"]
            )
        )

    # --------------------------------------
    # BUILD PDF
    # --------------------------------------

    pdf.build(elements)

    print("PDF report generated successfully!")

    return "reports/deadlock_detection_report.pdf"


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# STEP 1: PROCESS AND RESOURCE INPUT
# ==========================================

@app.route("/input", methods=["GET", "POST"])
def input_page():

    if request.method == "POST":

        try:

            p_count = int(request.form["process_count"])
            r_count = int(request.form["resource_count"])

            if not (1 <= p_count <= 20 and 1 <= r_count <= 20):

                return "Enter values between 1 and 20."

            return render_template(
                "names.html",
                p_count=p_count,
                r_count=r_count
            )

        except (ValueError, KeyError):

            return "Invalid input. Please enter valid numbers."

    return render_template("input.html")


# ==========================================
# STEP 2: PROCESS AND RESOURCE CONFIGURATION
# ==========================================

@app.route("/configure", methods=["POST"])
def configure():

    try:

        p_count = int(request.form["p_count"])
        r_count = int(request.form["r_count"])

        if not (1 <= p_count <= 20 and 1 <= r_count <= 20):

            return "Invalid process or resource count."

        processes = [
            request.form[f"process{i}"].strip()
            for i in range(p_count)
        ]

        resources = [
            request.form[f"resource{i}"].strip()
            for i in range(r_count)
        ]

        total = [
            int(request.form[f"total{i}"])
            for i in range(r_count)
        ]

        if (
            any(not x for x in processes + resources)
            or len(set(processes)) != p_count
            or len(set(resources)) != r_count
            or any(x <= 0 for x in total)
        ):

            return "Enter unique names and positive resource instances."

        return render_template(
            "matrix.html",
            processes=processes,
            resources=resources,
            total=total
        )

    except (ValueError, KeyError):

        return "Invalid configuration. Please try again."


# ==========================================
# STEP 3: MULTIPLE-INSTANCE DEADLOCK DETECTION
# ==========================================

@app.route("/detect", methods=["POST"])
def detect():

    try:

        # Get process and resource details
        processes = request.form.getlist("processes")
        resources = request.form.getlist("resources")

        total = [
            int(x)
            for x in request.form.getlist("total")
        ]

        p_count = len(processes)
        r_count = len(resources)

        if not p_count or not r_count:

            return "Invalid process or resource configuration."

        if len(total) != r_count:

            return "Invalid resource information."

        if (
            len(set(processes)) != p_count
            or len(set(resources)) != r_count
        ):

            return "Process and resource names must be unique."

        # --------------------------------------
        # READ MATRICES
        # --------------------------------------

        allocation = []
        request_matrix = []

        for i in range(p_count):

            allocation_row = [
                int(request.form[f"alloc_{i}_{j}"])
                for j in range(r_count)
            ]

            request_row = [
                int(request.form[f"req_{i}_{j}"])
                for j in range(r_count)
            ]

            allocation.append(allocation_row)
            request_matrix.append(request_row)

        # --------------------------------------
        # VALIDATE MATRIX VALUES
        # --------------------------------------

        if any(
            value < 0
            for row in allocation + request_matrix
            for value in row
        ):

            return "Matrix values cannot be negative."

        if any(value < 0 for value in total):

            return "Total resources cannot be negative."

        # --------------------------------------
        # CALCULATE ALLOCATED RESOURCES
        # --------------------------------------

        allocated = [
            sum(
                allocation[i][j]
                for i in range(p_count)
            )
            for j in range(r_count)
        ]

        if any(
            allocated[j] > total[j]
            for j in range(r_count)
        ):

            return "Allocated instances cannot exceed total instances."

        # --------------------------------------
        # CALCULATE AVAILABLE RESOURCES
        # --------------------------------------

        available = [
            total[j] - allocated[j]
            for j in range(r_count)
        ]

        # --------------------------------------
        # DEADLOCK DETECTION ALGORITHM
        # --------------------------------------

        work = available.copy()

        finish = [
            all(
                allocation[i][j] == 0
                for j in range(r_count)
            )
            for i in range(p_count)
        ]

        finish_order = [
            processes[i]
            for i in range(p_count)
            if finish[i]
        ]

        while True:

            found = False

            for i in range(p_count):

                if not finish[i] and all(
                    request_matrix[i][j] <= work[j]
                    for j in range(r_count)
                ):

                    # Release allocated resources
                    for j in range(r_count):

                        work[j] += allocation[i][j]

                    finish[i] = True

                    finish_order.append(processes[i])

                    found = True

            if not found:

                break

        # --------------------------------------
        # IDENTIFY DEADLOCKED PROCESSES
        # --------------------------------------

        deadlocked = [
            processes[i]
            for i in range(p_count)
            if not finish[i]
        ]

        # --------------------------------------
        # GENERATE RESOURCE ALLOCATION GRAPH
        # --------------------------------------

        graph_file = generate_graph(
            processes,
            resources,
            allocation,
            request_matrix,
            total,
            available,
            deadlocked
        )

        # --------------------------------------
        # GENERATE PDF REPORT
        # --------------------------------------

        pdf_file = generate_pdf_report(
            processes,
            resources,
            total,
            allocation,
            request_matrix,
            available,
            finish_order,
            deadlocked,
            graph_file
        )

        # --------------------------------------
        # DISPLAY FINAL RESULT
        # --------------------------------------

        return render_template(
            "result.html",
            processes=processes,
            resources=resources,
            total=total,
            allocation=allocation,
            request_matrix=request_matrix,
            available=available,
            finish_order=finish_order,
            deadlocked=deadlocked,
            graph_file=graph_file,
            pdf_file=pdf_file
        )

    except (ValueError, KeyError):

        return "Invalid matrix input. Enter valid non-negative integers."


# ==========================================
# RUN FLASK APPLICATION
# ==========================================

if __name__ == "__main__":
    import os

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )