// Away Team MUD — bar widget launcher.
import QtQuick
import Quickshell

Item {
    id: root
    implicitWidth: pill.implicitWidth
    implicitHeight: 28

    Rectangle {
        id: pill
        anchors.fill: parent
        implicitWidth: label.implicitWidth + 18
        radius: 6
        color: mouseArea.containsMouse ? "#313244" : "transparent"

        Text {
            id: label
            anchors.centerIn: parent
            text: "Away Team"
            color: "#89dceb"
            font.pixelSize: 13
            font.bold: mouseArea.containsMouse
        }

        MouseArea {
            id: mouseArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: Quickshell.execDetached([
                "bash", "-lc",
                "exec \"$HOME/.config/omarchy/plugins/io.github.sumoward.away-team-mud/scripts/launch.sh\""
            ])
        }
    }
}
