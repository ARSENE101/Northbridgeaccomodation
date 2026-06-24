from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QKeyEvent, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QDialog,
    QFormLayout,
    QFrame,
    QGraphicsDropShadowEffect,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from logic.accommodation_service import AccommodationService
from logic.models import Student


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class BackgroundWidget(QWidget):
    """Paints the soft academic backdrop behind every screen.

    A normal flat grey window would make the menu look like a generic form.
    This custom widget keeps the design professional but gives the background
    a visible university identity through a quiet gradient and faint building
    shapes. It is deliberately subtle so the menu remains the focal point.
    """

    def paintEvent(self, event) -> None:  # noqa: N802 - PyQt uses camelCase method names.
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect()
        gradient = QLinearGradient(QPointF(0, 0), QPointF(0, rect.height()))
        gradient.setColorAt(0.0, QColor("#eef3f6"))
        gradient.setColorAt(0.55, QColor("#dfe8ee"))
        gradient.setColorAt(1.0, QColor("#cfdde6"))
        painter.fillRect(rect, gradient)

        # These low-opacity shapes suggest a campus building without becoming
        # a distracting illustration or competing with the main menu panel.
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 255, 255, 56))
        base_y = int(rect.height() * 0.62)
        building_width = int(rect.width() * 0.72)
        start_x = int((rect.width() - building_width) / 2)
        painter.drawRect(start_x, base_y, building_width, int(rect.height() * 0.2))

        column_count = 7
        gap = building_width / (column_count + 1)
        painter.setBrush(QColor(255, 255, 255, 72))
        for index in range(column_count):
            column_x = int(start_x + gap * (index + 1) - 12)
            painter.drawRoundedRect(column_x, base_y - 36, 24, int(rect.height() * 0.25), 5, 5)

        roof = QPainterPath()
        roof.moveTo(start_x - 35, base_y - 36)
        roof.lineTo(rect.width() / 2, base_y - 104)
        roof.lineTo(start_x + building_width + 35, base_y - 36)
        roof.closeSubpath()
        painter.setBrush(QColor(255, 255, 255, 50))
        painter.drawPath(roof)

        super().paintEvent(event)


class MenuButton(QPushButton):
    """Custom-painted menu button matching the supplied reference style.

    QPushButton is still used so the app keeps normal keyboard and mouse
    behaviour, but the visual drawing is custom. This avoids the plain
    operating-system button look and gives the four main options their
    distinctive curved, elevated shape.
    """

    def __init__(self, text: str) -> None:
        super().__init__(text)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(510, 66)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(13)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(38, 52, 65, 92))
        self.setGraphicsEffect(shadow)

    def enterEvent(self, event) -> None:  # noqa: N802
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:  # noqa: N802
        self.update()
        super().leaveEvent(event)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        self.update()
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        self.update()
        super().mouseReleaseEvent(event)

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # The adjusted rectangle leaves room for the border and drop shadow.
        rect = QRectF(self.rect()).adjusted(5, 4, -5, -8)
        path = self._curved_button_path(rect)

        top_colour = QColor("#0E5A85")
        bottom_colour = QColor("#073F63")
        if self.underMouse():
            top_colour = QColor("#126895")
            bottom_colour = QColor("#084B72")
        if self.isDown():
            top_colour = QColor("#073F63")
            bottom_colour = QColor("#0E5A85")

        fill = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        fill.setColorAt(0.0, top_colour)
        fill.setColorAt(1.0, bottom_colour)
        painter.fillPath(path, fill)

        # The pale outline is one of the strongest visual cues in the sample.
        painter.setPen(QPen(QColor("#B8BDC3"), 3))
        painter.drawPath(path)

        # A gentle top highlight gives depth without making the button flashy.
        highlight = QPainterPath()
        highlight.moveTo(rect.left() + 34, rect.top() + 9)
        highlight.cubicTo(
            rect.left() + rect.width() * 0.32,
            rect.top() + 1,
            rect.left() + rect.width() * 0.68,
            rect.top() + 1,
            rect.right() - 34,
            rect.top() + 9,
        )
        painter.setPen(QPen(QColor(255, 255, 255, 55), 2))
        painter.drawPath(highlight)

        font = QFont("Segoe UI", 14, QFont.Weight.Bold)
        painter.setFont(font)
        painter.setPen(QColor("#FFFFFF"))
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, self.text())

    @staticmethod
    def _curved_button_path(rect: QRectF) -> QPainterPath:
        """Builds the smooth button outline seen in the reference image."""

        path = QPainterPath()
        radius = 13
        path.moveTo(rect.left() + radius, rect.top() + 3)
        path.cubicTo(
            rect.left() + rect.width() * 0.32,
            rect.top() - 2,
            rect.left() + rect.width() * 0.68,
            rect.top() - 2,
            rect.right() - radius,
            rect.top() + 3,
        )
        path.quadTo(rect.right() - 1, rect.top() + 3, rect.right() - 1, rect.top() + radius)
        path.lineTo(rect.right() - 1, rect.bottom() - radius)
        path.quadTo(rect.right() - 1, rect.bottom() - 3, rect.right() - radius, rect.bottom() - 3)
        path.cubicTo(
            rect.left() + rect.width() * 0.68,
            rect.bottom() + 2,
            rect.left() + rect.width() * 0.32,
            rect.bottom() + 2,
            rect.left() + radius,
            rect.bottom() - 3,
        )
        path.quadTo(rect.left() + 1, rect.bottom() - 3, rect.left() + 1, rect.bottom() - radius)
        path.lineTo(rect.left() + 1, rect.top() + radius)
        path.quadTo(rect.left() + 1, rect.top() + 3, rect.left() + radius, rect.top() + 3)
        path.closeSubpath()
        return path


class MainWindow(QMainWindow):
    """Main PyQt window for the accommodation system.

    The program starts on a simple menu because that is how office staff are
    expected to approach the system: pick a task first, then enter details.
    The underlying logic still supports the full workflow in one place because
    student entry, room search, and room allocation depend on the same data.
    """

    def __init__(self, service: AccommodationService) -> None:
        super().__init__()
        self.service = service

        # These attributes store the current UI selections. They are separate
        # from the business logic so changing a table row does not immediately
        # change the actual allocation data.
        self.selected_room_id: int | None = None
        self._student_ids_by_index: dict[int, int] = {}
        self._hall_ids_by_index: dict[QComboBox, dict[int, int | None]] = {}

        self.setWindowTitle("Northbridge Accommodation System")
        self.resize(1180, 780)
        self.setMinimumSize(1000, 680)
        self.setStyleSheet(STYLESHEET)

        root = BackgroundWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)

        # QStackedWidget lets us show one screen at a time: the main menu,
        # the allocation workspace, or the availability/income screen.
        self.stack = QStackedWidget()
        self.menu_page = self._build_menu_page()
        self.workspace_page = self._build_allocation_workspace()
        self.availability_page = self._build_availability_page()
        self.stack.addWidget(self.menu_page)
        self.stack.addWidget(self.workspace_page)
        self.stack.addWidget(self.availability_page)
        root_layout.addWidget(self.stack)

        self.setCentralWidget(root)
        self.refresh_all()
        self._center_on_screen()

    def _center_on_screen(self) -> None:
        """Places the app in the middle of the user's screen on startup."""

        screen = self.screen() or QApplication.primaryScreen()
        if screen is None:
            return
        window_frame = self.frameGeometry()
        window_frame.moveCenter(screen.availableGeometry().center())
        self.move(window_frame.topLeft())

    def _build_menu_page(self) -> QWidget:
        page = QWidget()
        page.setObjectName("MenuPage")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.addStretch()

        panel = QFrame()
        panel.setObjectName("MenuPanel")
        panel.setFixedWidth(620)
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(42, 30, 42, 26)
        panel_layout.setSpacing(20)
        panel_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        logo = QLabel()
        logo.setFixedSize(300, 118)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_path = PROJECT_ROOT / "NorthBridgeUniversityLogo.png"
        if logo_path.exists():
            pixmap = QPixmap(str(logo_path))
            logo.setPixmap(
                pixmap.scaled(
                    logo.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        else:
            # Fallback text keeps the UI usable if the image is moved.
            logo.setText("NORTHBRIDGE\nUNIVERSITY")
            logo.setObjectName("LogoFallback")
        panel_layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignHCenter)

        buttons = [
            ("1. Enter a new student", self.show_student_entry),
            ("2. Search for room", self.show_room_search),
            ("3. Allocate room", self.show_room_allocation),
            ("4. Show availability", self.show_availability),
        ]
        for label, handler in buttons:
            button = MenuButton(label)
            button.clicked.connect(handler)
            panel_layout.addWidget(button, alignment=Qt.AlignmentFlag.AlignHCenter)

        exit_label = QLabel("Press 0 to exit")
        exit_label.setObjectName("ExitLabel")
        exit_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_layout.addWidget(exit_label, alignment=Qt.AlignmentFlag.AlignHCenter)

        layout.addWidget(panel, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addStretch()
        return page

    def _build_allocation_workspace(self) -> QWidget:
        """Builds the cleaner workspace used by menu buttons 1, 2, and 3.

        The first version placed student entry, search, allocation, and a large
        allocations table on the same screen. That solved the workflow, but it
        made the screen feel cramped. This version keeps one shared workspace
        for the related controls, then hides or shows sections depending on the
        menu task the staff member chose.
        """

        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(36, 28, 36, 28)

        panel = QFrame()
        panel.setObjectName("WorkspacePanel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(20, 16, 20, 20)
        panel_layout.setSpacing(14)

        header = QHBoxLayout()
        back_button = QPushButton("Back to Main Menu")
        back_button.setObjectName("SecondaryButton")
        back_button.clicked.connect(self.show_main_menu)
        self.workspace_title = QLabel("Enter a new student")
        self.workspace_title.setObjectName("PageTitle")
        header.addWidget(back_button)
        header.addWidget(self.workspace_title)
        header.addStretch()
        panel_layout.addLayout(header)

        self.workspace_hint_label = QLabel("")
        self.workspace_hint_label.setObjectName("PageHint")
        self.workspace_hint_label.setWordWrap(True)
        panel_layout.addWidget(self.workspace_hint_label)

        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(14)

        self.student_group = self._build_student_group()
        self.preferences_group = self._build_preferences_group()
        self.results_group = self._build_results_group()

        left_column = QVBoxLayout()
        left_column.addWidget(self.student_group)
        left_column.addWidget(self.preferences_group)
        left_column.addStretch()

        grid.addLayout(left_column, 0, 0)
        grid.addWidget(self.results_group, 0, 1)
        grid.setColumnStretch(0, 2)
        grid.setColumnStretch(1, 3)
        panel_layout.addLayout(grid)

        # The allocations table is still available through a popup, but it is
        # no longer placed directly on the task screen. Keeping a hidden table
        # here means the existing refresh method can still update it safely.
        self.allocations_table = self._make_table()
        self.allocations_table.hide()

        outer.addWidget(panel)
        return page

    def _build_student_group(self) -> QGroupBox:
        student_group = QGroupBox("Student Details")
        student_form = QFormLayout(student_group)
        student_form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        student_form.setVerticalSpacing(10)
        student_form.setHorizontalSpacing(14)

        # The picker loads students from students.csv. Choosing "New student"
        # clears the form so staff can enter someone who is not in the file.
        self.student_picker = QComboBox()
        self.student_picker.currentIndexChanged.connect(self._fill_student_from_picker)

        self.student_id_input = QLineEdit()
        self.student_name_input = QLineEdit()
        self.email_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.year_input = QSpinBox()
        self.year_input.setRange(1, 8)
        self.support_input = QLineEdit()
        self.course_input = QLineEdit()

        save_student_button = QPushButton("Save Student Details")
        save_student_button.clicked.connect(self.save_student_details)

        student_form.addRow("Existing Student", self.student_picker)
        student_form.addRow("Student ID", self.student_id_input)
        student_form.addRow("Name", self.student_name_input)
        student_form.addRow("Email", self.email_input)
        student_form.addRow("Phone", self.phone_input)
        student_form.addRow("Year", self.year_input)
        student_form.addRow("Support Need", self.support_input)
        student_form.addRow("Course", self.course_input)
        student_form.addRow("", save_student_button)
        return student_group

    def _build_preferences_group(self) -> QGroupBox:
        preferences_group = QGroupBox("Room Preferences")
        preferences_form = QFormLayout(preferences_group)
        preferences_form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        preferences_form.setVerticalSpacing(10)
        preferences_form.setHorizontalSpacing(14)

        self.hall_combo = QComboBox()
        self.room_type_combo = QComboBox()
        self.max_budget_input = QSpinBox()
        self.max_budget_input.setRange(0, 1000)
        self.max_budget_input.setPrefix("GBP ")
        self.max_budget_input.setSpecialValueText("No limit")
        self.academic_year_input = QLineEdit("2025/26")
        self.ground_floor_checkbox = QCheckBox("Ground floor")

        self.search_button = QPushButton("Find Rooms")
        self.search_button.clicked.connect(self.find_rooms)

        preferences_form.addRow("Hall", self.hall_combo)
        preferences_form.addRow("Room Type", self.room_type_combo)
        preferences_form.addRow("Max Weekly Rent", self.max_budget_input)
        preferences_form.addRow("Academic Year", self.academic_year_input)
        preferences_form.addRow("Access", self.ground_floor_checkbox)
        preferences_form.addRow("", self.search_button)
        return preferences_group

    def _build_results_group(self) -> QGroupBox:
        results_group = QGroupBox("Suitable Rooms")
        results_layout = QVBoxLayout(results_group)

        self.room_results_table = self._make_table()
        self.room_results_table.setMinimumHeight(200)
        self.room_results_table.itemSelectionChanged.connect(self._capture_selected_room)

        self.allocate_button = QPushButton("Allocate Selected Room")
        self.allocate_button.clicked.connect(self.allocate_selected_room)

        view_allocations_button = QPushButton("View Allocations")
        view_allocations_button.setObjectName("SecondaryButton")
        view_allocations_button.clicked.connect(self.show_allocations_dialog)

        save_button = QPushButton("Save CSV")
        save_button.setObjectName("SecondaryButton")
        save_button.clicked.connect(self.save_allocations)

        self.status_label = QLabel("Choose a task from the menu to begin.")
        self.status_label.setObjectName("Status")
        self.status_label.setWordWrap(True)

        action_row = QHBoxLayout()
        action_row.addWidget(self.status_label)
        action_row.addStretch()
        action_row.addWidget(view_allocations_button)
        action_row.addWidget(save_button)
        action_row.addWidget(self.allocate_button)

        results_layout.addWidget(self.room_results_table)
        results_layout.addLayout(action_row)
        return results_group

    def _build_current_allocations_group(self) -> QGroupBox:
        allocations_group = QGroupBox("Current Allocations")
        allocations_layout = QVBoxLayout(allocations_group)

        button_row = QHBoxLayout()
        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.refresh_all)
        save_button = QPushButton("Save CSV")
        save_button.clicked.connect(self.save_allocations)
        reset_button = QPushButton("Reset Session")
        reset_button.clicked.connect(self.reset_allocations)
        button_row.addWidget(refresh_button)
        button_row.addWidget(save_button)
        button_row.addWidget(reset_button)
        button_row.addStretch()

        self.allocations_table = self._make_table()
        self.allocations_table.setMinimumHeight(180)
        allocations_layout.addLayout(button_row)
        allocations_layout.addWidget(self.allocations_table)
        return allocations_group

    def _build_availability_page(self) -> QWidget:
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(36, 28, 36, 28)

        panel = QFrame()
        panel.setObjectName("WorkspacePanel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(20, 16, 20, 20)
        panel_layout.setSpacing(14)

        header = QHBoxLayout()
        back_button = QPushButton("Back to Main Menu")
        back_button.setObjectName("SecondaryButton")
        back_button.clicked.connect(self.show_main_menu)
        page_title = QLabel("Show availability")
        page_title.setObjectName("PageTitle")
        header.addWidget(back_button)
        header.addWidget(page_title)
        header.addStretch()
        panel_layout.addLayout(header)

        vacancies_group = QGroupBox("Vacant Rooms")
        vacancies_layout = QVBoxLayout(vacancies_group)
        filter_row = QHBoxLayout()
        self.vacancy_hall_combo = QComboBox()
        self.vacancy_type_combo = QComboBox()
        self.vacancy_budget_input = QSpinBox()
        self.vacancy_budget_input.setRange(0, 1000)
        self.vacancy_budget_input.setPrefix("GBP ")
        self.vacancy_budget_input.setSpecialValueText("No limit")
        self.vacancy_ground_floor = QCheckBox("Ground floor")
        apply_button = QPushButton("Apply")
        apply_button.clicked.connect(self.refresh_vacancies)

        filter_row.addWidget(QLabel("Hall"))
        filter_row.addWidget(self.vacancy_hall_combo)
        filter_row.addWidget(QLabel("Type"))
        filter_row.addWidget(self.vacancy_type_combo)
        filter_row.addWidget(QLabel("Budget"))
        filter_row.addWidget(self.vacancy_budget_input)
        filter_row.addWidget(self.vacancy_ground_floor)
        filter_row.addWidget(apply_button)
        filter_row.addStretch()

        self.vacancies_table = self._make_table()
        self.vacancies_table.setMinimumHeight(300)
        vacancies_layout.addLayout(filter_row)
        vacancies_layout.addWidget(self.vacancies_table)

        income_group = QGroupBox("Accommodation Income")
        income_layout = QVBoxLayout(income_group)
        controls = QHBoxLayout()
        self.weeks_input = QSpinBox()
        self.weeks_input.setRange(1, 52)
        self.weeks_input.setValue(40)
        self.weeks_input.valueChanged.connect(self.refresh_income)
        controls.addWidget(QLabel("Weeks"))
        controls.addWidget(self.weeks_input)
        controls.addStretch()

        metrics = QHBoxLayout()
        self.allocated_rooms_label = self._metric_label()
        self.weekly_income_label = self._metric_label()
        self.period_income_label = self._metric_label()
        metrics.addWidget(self.allocated_rooms_label)
        metrics.addWidget(self.weekly_income_label)
        metrics.addWidget(self.period_income_label)

        self.income_by_hall_table = self._make_table()
        self.income_by_hall_table.setMaximumHeight(140)
        income_layout.addLayout(controls)
        income_layout.addLayout(metrics)
        income_layout.addWidget(self.income_by_hall_table)

        panel_layout.addWidget(vacancies_group)
        panel_layout.addWidget(income_group)
        outer.addWidget(panel)
        return page

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802
        """Supports the numbered menu behaviour shown by the screen design."""

        if self.stack.currentWidget() == self.menu_page:
            if event.key() == Qt.Key.Key_0:
                self.close()
                return
            if event.key() == Qt.Key.Key_1:
                self.show_student_entry()
                return
            if event.key() == Qt.Key.Key_2:
                self.show_room_search()
                return
            if event.key() == Qt.Key.Key_3:
                self.show_room_allocation()
                return
            if event.key() == Qt.Key.Key_4:
                self.show_availability()
                return
        elif event.key() == Qt.Key.Key_Escape:
            self.show_main_menu()
            return
        super().keyPressEvent(event)

    def show_main_menu(self) -> None:
        self.stack.setCurrentWidget(self.menu_page)

    def show_student_entry(self) -> None:
        self.workspace_title.setText("Enter a new student")
        self.workspace_hint_label.setText(
            "Use this screen to enter or update a student's details before searching for a room."
        )
        self._set_workspace_sections(
            show_student=True,
            show_preferences=False,
            show_results=False,
            allow_allocation=False,
        )
        self._clear_student_form()
        self.selected_room_id = None
        self.status_label.setText("Enter the student details, then save or find a room.")
        self.stack.setCurrentWidget(self.workspace_page)
        self.student_id_input.setFocus()

    def show_room_search(self) -> None:
        self.workspace_title.setText("Search for room")
        self.workspace_hint_label.setText(
            "Choose a student, set any room preferences, then find matching vacant rooms."
        )
        self._set_workspace_sections(
            show_student=True,
            show_preferences=True,
            show_results=True,
            allow_allocation=False,
        )
        self.status_label.setText("Search results will appear here. Use Allocate room from the menu when ready.")
        self.stack.setCurrentWidget(self.workspace_page)
        self.student_picker.setFocus()

    def show_room_allocation(self) -> None:
        self.workspace_title.setText("Allocate room")
        self.workspace_hint_label.setText(
            "Find suitable rooms, select one row from the results table, then allocate it to the student."
        )
        self._set_workspace_sections(
            show_student=True,
            show_preferences=True,
            show_results=True,
            allow_allocation=True,
        )
        self.status_label.setText("Find rooms, select one from the table, then allocate it.")
        self.stack.setCurrentWidget(self.workspace_page)
        self.room_results_table.setFocus()

    def show_availability(self) -> None:
        self.refresh_vacancies()
        self.refresh_income()
        self.stack.setCurrentWidget(self.availability_page)

    def _set_workspace_sections(
        self,
        show_student: bool,
        show_preferences: bool,
        show_results: bool,
        allow_allocation: bool,
    ) -> None:
        """Shows only the sections needed for the selected menu task.

        This is the key fix for the crowded screen: each menu choice now has a
        focused view instead of forcing every tool and table onto the page.
        """

        self.student_group.setVisible(show_student)
        self.preferences_group.setVisible(show_preferences)
        self.results_group.setVisible(show_results)
        self.allocate_button.setVisible(allow_allocation)

    def show_allocations_dialog(self) -> None:
        """Displays allocations separately so the task screen stays readable."""

        dialog = QDialog(self)
        dialog.setWindowTitle("Current Allocations")
        dialog.resize(980, 520)

        layout = QVBoxLayout(dialog)
        table = self._make_table()
        self._fill_table(
            table,
            self.service.allocation_rows(),
            [
                "TenancyID",
                "StudentID",
                "StudentName",
                "RoomNumber",
                "HallName",
                "RoomType",
                "PricePerWeek",
                "AcademicYear",
            ],
        )
        layout.addWidget(table)

        button_row = QHBoxLayout()
        save_button = QPushButton("Save CSV")
        save_button.clicked.connect(self.save_allocations)
        reset_button = QPushButton("Reset Session")
        reset_button.clicked.connect(self.reset_allocations)
        close_button = QPushButton("Close")
        close_button.setObjectName("SecondaryButton")
        close_button.clicked.connect(dialog.accept)
        button_row.addWidget(save_button)
        button_row.addWidget(reset_button)
        button_row.addStretch()
        button_row.addWidget(close_button)
        layout.addLayout(button_row)

        dialog.exec()

    def refresh_all(self) -> None:
        """Reloads all UI controls from the current in-memory service data."""

        self._populate_student_picker()
        self._populate_hall_combo(self.hall_combo)
        self._populate_hall_combo(self.vacancy_hall_combo)
        self._populate_room_type_combo(self.room_type_combo)
        self._populate_room_type_combo(self.vacancy_type_combo)
        self.refresh_allocations()
        self.refresh_vacancies()
        self.refresh_income()

    def save_student_details(self) -> None:
        """Stores the form student in memory so it can be allocated later."""

        try:
            student = self._student_from_form()
        except ValueError as error:
            self._show_warning(str(error))
            return
        self.service.upsert_student(student)
        self._populate_student_picker()
        self.status_label.setText("Student details saved for this session.")

    def find_rooms(self) -> None:
        """Finds available rooms matching the student and preference form."""

        try:
            student = self._student_from_form()
        except ValueError as error:
            self._show_warning(str(error))
            return

        rows = self.service.find_suitable_rooms(
            student,
            hall_id=self._selected_hall_id(self.hall_combo),
            room_type=self._selected_room_type(self.room_type_combo),
            max_budget=self._selected_budget(self.max_budget_input),
            ground_floor_required=self.ground_floor_checkbox.isChecked(),
        )
        self._fill_table(
            self.room_results_table,
            rows,
            ["RoomID", "RoomNumber", "HallName", "Location", "RoomType", "PricePerWeek", "GroundFloor"],
        )
        self.selected_room_id = None
        self.status_label.setText(f"{len(rows)} room(s) found.")

    def allocate_selected_room(self) -> None:
        """Creates a new allocation for the selected room and current student."""

        if self.selected_room_id is None:
            self._show_warning("Select a room first.")
            return
        try:
            student = self._student_from_form()
            allocation = self.service.allocate_room(
                student,
                self.selected_room_id,
                self.academic_year_input.text(),
            )
        except ValueError as error:
            self._show_warning(str(error))
            return

        self.find_rooms()
        self.status_label.setText(f"Allocated tenancy {allocation.tenancy_id}.")
        self.refresh_allocations()
        self.refresh_vacancies()
        self.refresh_income()
        self._populate_student_picker()

    def refresh_allocations(self) -> None:
        self._fill_table(
            self.allocations_table,
            self.service.allocation_rows(),
            [
                "TenancyID",
                "StudentID",
                "StudentName",
                "RoomNumber",
                "HallName",
                "RoomType",
                "PricePerWeek",
                "AcademicYear",
            ],
        )

    def refresh_vacancies(self) -> None:
        rows = self.service.vacancy_rows(
            hall_id=self._selected_hall_id(self.vacancy_hall_combo),
            room_type=self._selected_room_type(self.vacancy_type_combo),
            max_budget=self._selected_budget(self.vacancy_budget_input),
            ground_floor_only=self.vacancy_ground_floor.isChecked(),
        )
        self._fill_table(
            self.vacancies_table,
            rows,
            ["RoomID", "RoomNumber", "HallName", "Location", "RoomType", "PricePerWeek", "GroundFloor"],
        )

    def refresh_income(self) -> None:
        summary = self.service.income_summary(self.weeks_input.value())
        self.allocated_rooms_label.setText(f"Allocated Rooms\n{summary['allocated_rooms']}")
        self.weekly_income_label.setText(f"Weekly Income\nGBP {summary['weekly_total']:.2f}")
        self.period_income_label.setText(
            f"{summary['weeks']}-Week Income\nGBP {summary['period_total']:.2f}"
        )
        rows = [
            {
                "HallName": hall,
                "WeeklyIncome": f"GBP {weekly:.2f}",
                "PeriodIncome": f"GBP {weekly * summary['weeks']:.2f}",
            }
            for hall, weekly in summary["by_hall"].items()
        ]
        self._fill_table(self.income_by_hall_table, rows, ["HallName", "WeeklyIncome", "PeriodIncome"])

    def save_allocations(self) -> None:
        default_path = PROJECT_ROOT / "allocations_export.csv"
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save allocations",
            str(default_path),
            "CSV files (*.csv)",
        )
        if not path:
            return
        self.service.save_allocations(path)
        QMessageBox.information(self, "Saved", f"Allocations saved to:\n{path}")

    def reset_allocations(self) -> None:
        answer = QMessageBox.question(
            self,
            "Reset Session",
            "Reset allocations to the original tenancy data?",
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.service.reset_allocations()
        self.selected_room_id = None
        self.status_label.setText("Allocations reset.")
        self.refresh_all()

    def _populate_student_picker(self) -> None:
        current_id = self._current_form_student_id()
        self.student_picker.blockSignals(True)
        self.student_picker.clear()
        self._student_ids_by_index = {0: -1}
        self.student_picker.addItem("New student")
        for student in self.service.existing_students():
            index = self.student_picker.count()
            self.student_picker.addItem(f"{student.student_id} - {student.name}")
            self._student_ids_by_index[index] = student.student_id
            if current_id == student.student_id:
                self.student_picker.setCurrentIndex(index)
        self.student_picker.blockSignals(False)

    def _populate_hall_combo(self, combo: QComboBox) -> None:
        combo.blockSignals(True)
        combo.clear()
        mapping: dict[int, int | None] = {0: None}
        combo.addItem("Any")
        for hall in self.service.halls_for_combo():
            mapping[combo.count()] = hall.hall_id
            combo.addItem(hall.name)
        self._hall_ids_by_index[combo] = mapping
        combo.blockSignals(False)

    def _populate_room_type_combo(self, combo: QComboBox) -> None:
        combo.blockSignals(True)
        combo.clear()
        combo.addItem("Any")
        for room_type in self.service.room_types():
            combo.addItem(room_type)
        combo.blockSignals(False)

    def _fill_student_from_picker(self) -> None:
        student_id = self._student_ids_by_index.get(self.student_picker.currentIndex())
        if student_id is None or student_id < 0:
            self._clear_student_form()
            return
        student = self.service.get_student(student_id)
        if student is None:
            return
        self.student_id_input.setText(str(student.student_id))
        self.student_name_input.setText(student.name)
        self.email_input.setText(student.email)
        self.phone_input.setText(student.phone)
        self.year_input.setValue(student.year)
        self.support_input.setText(student.support_need)
        self.course_input.setText(student.course)
        self.ground_floor_checkbox.setChecked("wheelchair" in student.support_need.lower())

    def _clear_student_form(self) -> None:
        self.student_picker.blockSignals(True)
        self.student_picker.setCurrentIndex(0)
        self.student_picker.blockSignals(False)
        self.student_id_input.clear()
        self.student_name_input.clear()
        self.email_input.clear()
        self.phone_input.clear()
        self.year_input.setValue(1)
        self.support_input.clear()
        self.course_input.clear()
        self.ground_floor_checkbox.setChecked(False)

    def _student_from_form(self) -> Student:
        try:
            student_id = int(self.student_id_input.text().strip())
        except ValueError as exc:
            raise ValueError("Enter a valid student ID.") from exc
        name = self.student_name_input.text().strip()
        if not name:
            raise ValueError("Enter the student's name.")
        return Student(
            student_id=student_id,
            name=name,
            email=self.email_input.text().strip(),
            phone=self.phone_input.text().strip(),
            year=self.year_input.value(),
            support_need=self.support_input.text().strip(),
            course=self.course_input.text().strip(),
        )

    def _current_form_student_id(self) -> int | None:
        try:
            return int(self.student_id_input.text().strip())
        except ValueError:
            return None

    def _capture_selected_room(self) -> None:
        selected = self.room_results_table.selectedItems()
        if not selected:
            self.selected_room_id = None
            return
        row = selected[0].row()
        room_id_item = self.room_results_table.item(row, 0)
        self.selected_room_id = int(room_id_item.text()) if room_id_item else None

    def _selected_hall_id(self, combo: QComboBox) -> int | None:
        return self._hall_ids_by_index.get(combo, {}).get(combo.currentIndex())

    @staticmethod
    def _selected_room_type(combo: QComboBox) -> str | None:
        return None if combo.currentIndex() <= 0 else combo.currentText()

    @staticmethod
    def _selected_budget(spinbox: QSpinBox) -> float | None:
        return None if spinbox.value() == 0 else float(spinbox.value())

    @staticmethod
    def _make_table() -> QTableWidget:
        table = QTableWidget()
        table.setAlternatingRowColors(True)
        table.setSortingEnabled(True)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        return table

    @staticmethod
    def _metric_label() -> QLabel:
        label = QLabel()
        label.setObjectName("Metric")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setMinimumHeight(78)
        return label

    @staticmethod
    def _fill_table(table: QTableWidget, rows: list[dict[str, object]], columns: list[str]) -> None:
        # Tables are rebuilt from dictionaries so the UI stays simple and each
        # screen can choose only the columns that are useful for that task.
        table.setSortingEnabled(False)
        table.clear()
        table.setColumnCount(len(columns))
        table.setHorizontalHeaderLabels(columns)
        table.setRowCount(len(rows))
        for row_index, row in enumerate(rows):
            for column_index, column in enumerate(columns):
                item = QTableWidgetItem(str(row.get(column, "")))
                if column.endswith("ID") or column in {"PricePerWeek", "WeeklyIncome", "PeriodIncome"}:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                table.setItem(row_index, column_index, item)
        table.resizeColumnsToContents()
        table.horizontalHeader().setStretchLastSection(True)
        table.setSortingEnabled(True)

    def _show_warning(self, message: str) -> None:
        QMessageBox.warning(self, "Northbridge Accommodation", message)


STYLESHEET = """
QWidget {
    font-family: Segoe UI, Arial, sans-serif;
    font-size: 10.5pt;
    color: #1f2933;
}
QWidget#MenuPage {
    background: transparent;
}
QFrame#MenuPanel {
    background: rgba(255, 255, 255, 228);
    border: 1px solid rgba(184, 189, 195, 170);
    border-radius: 10px;
}
QFrame#WorkspacePanel {
    background: rgba(255, 255, 255, 238);
    border: 1px solid #d9e2ec;
    border-radius: 8px;
}
QLabel#LogoFallback {
    color: #0B507A;
    font-size: 18pt;
    font-weight: 800;
}
QLabel#ExitLabel {
    color: #3f454c;
    font-size: 10pt;
    margin-top: 4px;
}
QLabel#PageTitle {
    font-size: 18pt;
    font-weight: 700;
    color: #0A4C74;
}
QGroupBox {
    border: 1px solid #d9e2ec;
    border-radius: 8px;
    background: #ffffff;
    margin-top: 14px;
    padding: 12px;
    font-weight: 600;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 4px;
}
QLineEdit, QComboBox, QSpinBox {
    min-height: 30px;
    border: 1px solid #bcccdc;
    border-radius: 6px;
    padding: 3px 8px;
    background: #ffffff;
}
QPushButton {
    min-height: 32px;
    border: 1px solid #315c72;
    border-radius: 6px;
    padding: 5px 12px;
    color: #ffffff;
    background: #315c72;
    font-weight: 600;
}
QPushButton:hover {
    background: #24495d;
}
QPushButton#SecondaryButton {
    color: #315c72;
    background: #f4f7fa;
    border: 1px solid #9fb3c8;
}
QPushButton#SecondaryButton:hover {
    background: #e9f0f5;
}
QTableWidget {
    border: 1px solid #d9e2ec;
    border-radius: 6px;
    background: #ffffff;
    alternate-background-color: #f4f7fa;
    gridline-color: #e6edf3;
}
QHeaderView::section {
    background: #e9f0f5;
    padding: 6px;
    border: none;
    border-right: 1px solid #d9e2ec;
    font-weight: 700;
}
QLabel#Metric {
    background: #ffffff;
    border: 1px solid #d9e2ec;
    border-radius: 8px;
    font-size: 12pt;
    font-weight: 700;
}
QLabel#Status {
    color: #315c72;
    font-weight: 600;
}
"""