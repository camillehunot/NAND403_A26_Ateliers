import math

from maya import cmds
from maya import OpenMayaUI as omui
from maya.api import OpenMaya as om 
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QSlider,
    QLabel,
    QPushButton,
)
from shiboken6 import wrapInstance


def maya_main_window():
    pointer = omui.MQtUtil.mainWindow()
    return wrapInstance(int(pointer), QWidget)


class RockMaker(QDialog):
    def __init__(self):
        super().__init__(maya_main_window())
        self.setWindowTitle("Rock Maker")
        self.setMinimumWidth(260)
        self.build_ui()

    def build_ui(self):
        main_layout = QVBoxLayout(self)
        form = QFormLayout()
        main_layout.addLayout(form)

    # /////////////// /////////////// Création des sliders /////////////// /////////////// /////////////// 

        self.subdivisions_slider = self.add_slider(form, "Subdivisions", 4, 64, 20)
        self.amplitude_slider = self.add_slider(form, "Amplitude", 0, 100, 30, divisor=100)
        self.frequency_slider = self.add_slider(form, "Frequency", 5, 80, 30, divisor=10)
        self.seed_slider = self.add_slider(form, "Seed", 0, 100, 0)


    # /////////////// /////////////// Connexion des sliders /////////////// /////////////// /////////////// 

        self.subdivisions_slider.valueChanged.connect(self.apply_modifications)
        self.amplitude_slider.valueChanged.connect(self.apply_modifications)
        self.frequency_slider.valueChanged.connect(self.apply_modifications)
        self.seed_slider.valueChanged.connect(self.apply_modifications)

    # /////////////// /////////////// Création et conenxion du bouton

        create_button = QPushButton("Create rock")
        create_button.clicked.connect(self.make_rock)
        main_layout.addWidget(create_button)





    def add_slider(self, form, name, minimum, maximum, value, divisor=1):
        slider = QSlider(Qt.Horizontal)
        slider.setRange(minimum, maximum)
        slider.setValue(value)

        value_label = QLabel(f"{value / divisor:g}")
        value_label.setMinimumWidth(30)
        slider.valueChanged.connect(lambda v: value_label.setText(f"{v / divisor:g}"))

        row = QHBoxLayout()
        row.addWidget(slider)
        row.addWidget(value_label)
        form.addRow(name, row)
        return slider



    def make_rock(self):
        self.create_rock(
            self.subdivisions_slider.value(),
            self.amplitude_slider.value() / 100,
            self.frequency_slider.value() / 10,
            self.seed_slider.value(),
        )



    def create_rock(self, subdivisions, amplitude, frequency, seed):

        cmds.polySphere(n="rock", sx=subdivisions, sy=subdivisions)
        self.apply_modifications()

        

    def apply_modifications(self):
        
        selection = cmds.ls(selection=True)
        if not selection:
            return

        selected_rock = selection[0]

        #trouve le poly de base
        history = cmds.listHistory(selected_rock)
        sphere_nodes = cmds.ls(history, type="polySphere")
        if not sphere_nodes:
            return
        sphere_base_node = sphere_nodes[0]

        tweak_nodes = cmds.ls(history, type="polyTweak")
        if tweak_nodes:
            cmds.delete(tweak_nodes)

        subdivisions = self.subdivisions_slider.value()

       #update subdivision
        cmds.setAttr(f"{sphere_base_node}.subdivisionsAxis", subdivisions)
        cmds.setAttr(f"{sphere_base_node}.subdivisionsHeight", subdivisions)



    # /////////////// partie généré avec de l'Aide de chat gpt pour éviter l'Accumulation des transformations /////////////// /////////////// /////////////// 
    #  Note pour moi : Demander de l'aide a Claudel pour mieux comprendre cette partie

        shapes = cmds.listRelatives(selected_rock, shapes=True)
        if shapes:
            num_verts = cmds.polyEvaluate(selected_rock, vertex=True)
            cmds.setAttr(
                f"{shapes[0]}.pnts[0:{num_verts - 1}]",
                *([0.0] * (num_verts * 3)),
                type="double3",
            )

    # ////////////////////////////// /////////////// /////////////// /////////////// /////////////// /////////////// /////////////// /////////////// 

        amplitude = self.amplitude_slider.value() / 100.0
        frequency = self.frequency_slider.value() / 10.0
        seed = self.seed_slider.value()

        self.applydeform(selected_rock, subdivisions, amplitude, frequency, seed)


    def applydeform(self, selected_rock, subdivisions, amplitude, frequency, seed):
        
        sel_list = om.MSelectionList()
        sel_list.add(selected_rock)
        dag_path = sel_list.getDagPath(0)
        mesh_fn = om.MFnMesh(dag_path)

        points = mesh_fn.getPoints(om.MSpace.kObject)

        
        for i in range(len(points)):
        
            
            x, y, z = points[i].x, points[i].y, points[i].z

            bump = self.get_bump(x, y, z, frequency, seed)*amplitude

        # étape 3 : déplacer chaque vertex avec un valeur aléatoire (get_bump)

            points[i].x = x + x * bump
            points[i].y = y + y * bump
            points[i].z = z + z * bump

        mesh_fn.setPoints(points, om.MSpace.kObject)

    def get_bump(self, x, y, z, frequency, seed):
            return (math.sin(x * frequency + seed)
                    + math.sin(y * frequency + seed * 2)
                    + math.sin(z * frequency + seed * 3)) / 3

        

def show_tool():
    global tool_window
    try:
        tool_window.close()
    except Exception:
        pass
    tool_window = RockMaker()
    tool_window.show()


show_tool()

