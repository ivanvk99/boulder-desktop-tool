from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from boulder_tool.core.models import AppInfo
from boulder_tool.core.pipeline import run_full_pipeline


class MainWindow(QMainWindow):
    """
    Main desktop window for the Boulder Polygon Tool.
    """

    def __init__(self) -> None:
        super().__init__()

        self.app_info = AppInfo()
        self.setWindowTitle(f"{self.app_info.name} v{self.app_info.version}")
        self.resize(950, 700)

        self._build_ui()
        self._set_default_paths()

    def _build_ui(self) -> None:
        """
        Build the window layout and widgets.
        """
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        title_label = QLabel("Boulder Polygon Tool")
        title_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        main_layout.addWidget(title_label)

        subtitle_label = QLabel(
            "Load a polygon shapefile, calculate metrics, run QC checks, and export results."
        )
        main_layout.addWidget(subtitle_label)

        form_layout = QGridLayout()
        main_layout.addLayout(form_layout)

        self.input_path_edit = QLineEdit()
        self.input_browse_button = QPushButton("Browse...")
        self.input_browse_button.clicked.connect(self.browse_input_file)

        form_layout.addWidget(QLabel("Input shapefile:"), 0, 0)
        form_layout.addWidget(self.input_path_edit, 0, 1)
        form_layout.addWidget(self.input_browse_button, 0, 2)

        self.output_dir_edit = QLineEdit()
        self.output_browse_button = QPushButton("Browse...")
        self.output_browse_button.clicked.connect(self.browse_output_dir)

        form_layout.addWidget(QLabel("Output folder:"), 1, 0)
        form_layout.addWidget(self.output_dir_edit, 1, 1)
        form_layout.addWidget(self.output_browse_button, 1, 2)

        self.neighbor_distance_spin = QDoubleSpinBox()
        self.neighbor_distance_spin.setRange(0.0, 100000.0)
        self.neighbor_distance_spin.setDecimals(3)
        self.neighbor_distance_spin.setValue(1.0)
        self.neighbor_distance_spin.setSuffix(" m")

        form_layout.addWidget(QLabel("Neighbor distance:"), 2, 0)
        form_layout.addWidget(self.neighbor_distance_spin, 2, 1)

        self.output_format_combo = QComboBox()
        self.output_format_combo.addItems(["gpkg", "shp"])

        form_layout.addWidget(QLabel("Output format:"), 3, 0)
        form_layout.addWidget(self.output_format_combo, 3, 1)

        button_row = QHBoxLayout()
        main_layout.addLayout(button_row)

        self.run_button = QPushButton("Run Analysis")
        self.run_button.clicked.connect(self.run_analysis)

        self.clear_button = QPushButton("Clear Results")
        self.clear_button.clicked.connect(self.clear_results)

        button_row.addWidget(self.run_button)
        button_row.addWidget(self.clear_button)

        self.status_label = QLabel("Ready.")
        main_layout.addWidget(self.status_label)

        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        main_layout.addWidget(self.results_text)

    def _set_default_paths(self) -> None:
        """
        Set sensible default input and output paths based on the project folder.
        """
        project_root = Path(__file__).resolve().parents[3]

        default_input = project_root / "data" / "input" / "Test_Manually_Picked_Boulders.shp"
        default_output = project_root / "outputs" / "latest_run"

        self.input_path_edit.setText(str(default_input))
        self.output_dir_edit.setText(str(default_output))

    def browse_input_file(self) -> None:
        """
        Open file dialog to choose an input shapefile.
        """
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select input shapefile",
            "",
            "Shapefiles (*.shp);;All files (*)",
        )

        if file_path:
            self.input_path_edit.setText(file_path)

    def browse_output_dir(self) -> None:
        """
        Open folder dialog to choose an output directory.
        """
        folder_path = QFileDialog.getExistingDirectory(
            self,
            "Select output folder",
            "",
        )

        if folder_path:
            self.output_dir_edit.setText(folder_path)

    def clear_results(self) -> None:
        """
        Clear the results area.
        """
        self.results_text.clear()
        self.status_label.setText("Ready.")

    def run_analysis(self) -> None:
        """
        Run the full processing pipeline using the current GUI settings.
        """
        input_path_text = self.input_path_edit.text().strip()
        output_dir_text = self.output_dir_edit.text().strip()
        neighbor_distance = self.neighbor_distance_spin.value()
        output_format = self.output_format_combo.currentText()

        if not input_path_text:
            QMessageBox.warning(self, "Missing input", "Please select an input shapefile.")
            return

        if not output_dir_text:
            QMessageBox.warning(self, "Missing output folder", "Please select an output folder.")
            return

        input_path = Path(input_path_text)
        output_dir = Path(output_dir_text)

        self.run_button.setEnabled(False)
        self.status_label.setText("Running analysis...")
        QApplication.processEvents()

        try:
            result = run_full_pipeline(
                input_path=input_path,
                output_dir=output_dir,
                neighbor_distance=neighbor_distance,
                output_format=output_format,
                id_prefix="BLD",
                base_name=None,
            )
        except Exception as exc:
            QMessageBox.critical(self, "Analysis failed", str(exc))
            self.status_label.setText("Analysis failed.")
            self.run_button.setEnabled(True)
            return

        self.results_text.setPlainText(result.summary_text)
        self.status_label.setText("Analysis completed successfully.")
        self.run_button.setEnabled(True)

        QMessageBox.information(
            self,
            "Analysis complete",
            (
                "The analysis finished successfully.\n\n"
                f"Dataset saved to:\n{result.output_dataset_path}\n\n"
                f"Report saved to:\n{result.report_path}"
            ),
        )


def launch_app() -> None:
    """
    Launch the PySide6 desktop application.
    """
    app = QApplication.instance()
    if app is None:
        app = QApplication([])

    window = MainWindow()
    window.show()

    app.exec()