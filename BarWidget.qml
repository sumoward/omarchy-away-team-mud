// Away Team MUD — bar widget launcher.
import QtQuick
import Quickshell
import qs.Ui

BarWidget {
    id: root
    moduleName: "io.github.sumoward.away-team-mud"

    readonly property string launcher: decodeURIComponent(
        String(Qt.resolvedUrl("scripts/launch.sh")).replace(/^file:\/\//, ""))

    implicitWidth: button.implicitWidth
    implicitHeight: button.implicitHeight

    function launch() {
        Quickshell.execDetached(["bash", "-lc", "exec \"$1\"", "away-team-mud", root.launcher])
    }

    WidgetButton {
        id: button
        anchors.fill: parent
        bar: root.bar
        text: root.vertical ? "AT" : "Away Team"
        tooltipText: "Play Away Team MUD"
        onPressed: root.launch()
    }
}
