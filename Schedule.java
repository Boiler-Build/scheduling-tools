import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

public class Schedule {
    private String fileName;
    private boolean hasConflict;
    private final String[][] schedule;

    public Schedule(String fileName, boolean hasConflict) {
        this.fileName = fileName;
        this.hasConflict = hasConflict;
        this.schedule = null;
    }

    public Schedule(String[][] schedule) {
        this.schedule = copySchedule(schedule);
        this.hasConflict = false;
    }

    private static String[][] copySchedule(String[][] source) {
        String[][] copy = new String[source.length][];
        for (int day = 0; day < source.length; day++) {
            copy[day] = source[day].clone();
        }
        return copy;
    }

    public void save(Path path) throws IOException {
        Files.writeString(path, formatSchedule(), StandardCharsets.UTF_8);
        this.fileName = path.toString();
    }

    public String scheduleToString() {
        if (schedule != null) {
            return formatSchedule();
        }
        try {
            return Files.readString(Path.of(fileName));
        } catch (IOException e) {
            throw new IllegalStateException("Could not read schedule snapshot: " + fileName, e);
        }
    }

    public boolean hasConflict() {
        return hasConflict;
    }

    public String getFileName() {
        return fileName;
    }

    private String formatSchedule() {
        StringBuilder output = new StringBuilder();
        String[] days = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday"};
        int[] columnWidths = new int[days.length + 1];
        columnWidths[0] = String.format("%02d:00-%02d:00", 0, 1).length();
        for (int day = 0; day < days.length; day++) {
            columnWidths[day + 1] = days[day].length();
            for (String activity : schedule[day]) {
                columnWidths[day + 1] = Math.max(columnWidths[day + 1], activity.length());
            }
        }

        appendBorder(output, columnWidths);
        appendRow(output, columnWidths, "Time", days);
        appendBorder(output, columnWidths);
        for (int hour = 0; hour < schedule[0].length; hour++) {
            String[] activities = new String[days.length];
            for (int day = 0; day < days.length; day++) {
                activities[day] = schedule[day][hour];
            }
            appendRow(output, columnWidths, String.format("%02d:00-%02d:00", hour, hour + 1), activities);
        }
        appendBorder(output, columnWidths);
        return output.toString();
    }

    private static void appendBorder(StringBuilder output, int[] columnWidths) {
        for (int width : columnWidths) {
            output.append('+').append("-".repeat(width + 2));
        }
        output.append('+').append(System.lineSeparator());
    }

    private static void appendRow(StringBuilder output, int[] columnWidths, String firstCell,
            String[] remainingCells) {
        String[] cells = new String[remainingCells.length + 1];
        cells[0] = firstCell;
        System.arraycopy(remainingCells, 0, cells, 1, remainingCells.length);
        for (int i = 0; i < cells.length; i++) {
            output.append(String.format("| %-" + columnWidths[i] + "s ", cells[i]));
        }
        output.append('|').append(System.lineSeparator());
    }
}
