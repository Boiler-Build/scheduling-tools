import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Scanner;
import java.util.Set;
import java.util.UUID;

public class Main {
    private static final int DAY_COUNT = 5;
    private static final int HOURS_PER_DAY = 24;
    private static final Path SNAPSHOT_DIRECTORY = Path.of("scheduleSnapshots");
    private static final List<Schedule> scheduleSnapshots = new ArrayList<>();

    public static void main(String[] args) throws IOException {
        Scanner scanner = new Scanner(System.in);
        List<Subject> subjects = readSubjects(scanner);
        subjects.sort(Comparator.comparingInt(Subject::getPriority));

        List<String[][]> possibleSchedules = new ArrayList<>();
        possibleSchedules.add(emptySchedule());
        List<Subject> acceptedSubjects = new ArrayList<>();

        for (Subject subject : subjects) {
            List<String[][]> extendedSchedules = extendSchedules(possibleSchedules, subject);
            if (extendedSchedules.isEmpty()) {
                System.out.println("DROPPED: " + subject.getName());
            } else {
                acceptedSubjects.add(subject);
                possibleSchedules = extendedSchedules;
            }
        }

        Files.createDirectories(SNAPSHOT_DIRECTORY);
        String runId = UUID.randomUUID().toString();
        for (int i = 0; i < possibleSchedules.size(); i++) {
            Schedule schedule = new Schedule(possibleSchedules.get(i));
            Path snapshotPath = SNAPSHOT_DIRECTORY.resolve(
                    String.format("schedule-%s-%04d.txt", runId, i + 1));
            schedule.save(snapshotPath);
            scheduleSnapshots.add(schedule);
        }

        System.out.println("Accepted classes: " + acceptedSubjects.size());
        System.out.println("Saved " + scheduleSnapshots.size() + " schedule snapshots in '"
                + SNAPSHOT_DIRECTORY + "'.");
        if (!scheduleSnapshots.isEmpty()) {
            System.out.println("First schedule:");
            System.out.print(scheduleSnapshots.get(0).scheduleToString());
        }
    }

    public static List<Schedule> getScheduleSnapshots() {
        return Collections.unmodifiableList(scheduleSnapshots);
    }

    private static List<Subject> readSubjects(Scanner scanner) {
        List<Subject> subjects = new ArrayList<>();
        System.out.println("=== Weekday Schedule Setup ===");
        while (true) {
            System.out.print("Enter class name or 'done': ");
            String name = scanner.nextLine().trim();
            if (name.equalsIgnoreCase("done")) {
                break;
            }
            if (name.isEmpty()) {
                throw new IllegalArgumentException("Class name cannot be empty");
            }

            System.out.print("Campus (1 = Indianapolis, 2 = West Lafayette): ");
            String campus = scanner.nextLine().trim();
            if (!campus.equals("1") && !campus.equals("2")) {
                throw new IllegalArgumentException("Campus must be 1 or 2");
            }
            boolean isWestLafayette = campus.equals("2");

            System.out.print("Class length in hours (e.g., 1 or 1.5): ");
            double classLength = Double.parseDouble(scanner.nextLine().trim());
            if (!Double.isFinite(classLength) || classLength <= 0) {
                throw new IllegalArgumentException("Class length must be a positive number of hours");
            }

            System.out.print("How many time options does " + name + " have? ");
            int optionCount = Integer.parseInt(scanner.nextLine().trim());
            if (optionCount <= 0) {
                throw new IllegalArgumentException("Each class must have at least one option");
            }
            String[] dates = new String[optionCount];
            double[] times = new double[optionCount];
            for (int i = 0; i < optionCount; i++) {
                System.out.print("  Time option " + (i + 1)
                        + " meeting days (e.g., MWF, T, R): ");
                dates[i] = scanner.nextLine().trim();
                parseDays(dates[i]);
                System.out.print("  Start time for those days (HH.MM or HH:MM, e.g., 9.30): ");
                times[i] = parseTime(scanner.nextLine().trim());
            }
            System.out.print("Priority for " + name + " (1 = highest): ");
            int priority = Integer.parseInt(scanner.nextLine().trim());
            subjects.add(new Subject(name, classLength, priority, dates, times, isWestLafayette));
        }
        return subjects;
    }

    private static List<String[][]> extendSchedules(List<String[][]> schedules, Subject subject) {
        List<String[][]> extended = new ArrayList<>();
        Set<String> uniqueSchedules = new HashSet<>();
        int durationMinutes = (int) Math.round(subject.classLength() * 60);
        if (durationMinutes <= 0) {
            throw new IllegalArgumentException("Class length must be at least one minute");
        }

        for (String[][] schedule : schedules) {
            for (int option = 0; option < subject.getOptionCount(); option++) {
                int[] days = parseDays(subject.getDate(option));
                int start = toMinutes(subject.getTime(option));
                int end = start + durationMinutes;
                String[][] placed = placeClass(schedule, subject, days, start, end);
                if (placed != null) {
                    String key = scheduleKey(placed);
                    if (uniqueSchedules.add(key)) {
                        extended.add(placed);
                    }
                }
            }
        }
        return extended;
    }

    private static String[][] placeClass(String[][] original, Subject subject, int[] days,
            int start, int end) {
        int blockStart = subject.isWl() ? start - 120 : start;
        int blockEnd = subject.isWl() ? end + 120 : end;
        if (start < 0 || end > HOURS_PER_DAY * 60 || start >= end
                || blockStart < 0 || blockEnd > HOURS_PER_DAY * 60) {
            return null;
        }

        int firstSlot = blockStart / 60;
        int lastSlot = (blockEnd - 1) / 60;
        for (int day : days) {
            for (int hour = firstSlot; hour <= lastSlot; hour++) {
                if (!original[day][hour].equals("Free")) {
                    return null;
                }
            }
        }

        String[][] placed = copySchedule(original);
        String classLabel = subject.isWl() ? subject.getName() + " (WL)" : subject.getName();
        for (int day : days) {
            for (int hour = firstSlot; hour <= lastSlot; hour++) {
                int slotStart = hour * 60;
                boolean classInSlot = start < slotStart + 60 && end > slotStart;
                placed[day][hour] = classInSlot ? classLabel : "shuttle time";
            }
        }
        return placed;
    }

    private static int[] parseDays(String dayPattern) {
        if (dayPattern == null || dayPattern.trim().isEmpty()) {
            throw new IllegalArgumentException("Meeting days cannot be empty");
        }

        String normalized = dayPattern.trim().toUpperCase();
        List<Integer> days = new ArrayList<>();
        if (normalized.matches("[MTWRF]+")) {
            for (int i = 0; i < normalized.length(); i++) {
                addDay(days, dayIndex(normalized.substring(i, i + 1)));
            }
        } else {
            String[] tokens = normalized.split("[,\\s]+");
            for (String token : tokens) {
                addDay(days, dayIndex(token));
            }
        }

        int[] result = new int[days.size()];
        for (int i = 0; i < days.size(); i++) {
            result[i] = days.get(i);
        }
        return result;
    }

    private static void addDay(List<Integer> days, int day) {
        if (days.contains(day)) {
            throw new IllegalArgumentException("A meeting day cannot be repeated");
        }
        days.add(day);
    }

    private static int dayIndex(String day) {
        String normalized = day.trim().toLowerCase();
        switch (normalized) {
            case "m":
            case "mon":
            case "monday":
                return 0;
            case "t":
            case "tu":
            case "tue":
            case "tues":
            case "tuesday":
                return 1;
            case "w":
            case "wed":
            case "wednesday":
                return 2;
            case "r":
            case "th":
            case "thu":
            case "thur":
            case "thurs":
            case "thursday":
                return 3;
            case "f":
            case "fri":
            case "friday":
                return 4;
            default:
                throw new IllegalArgumentException("Unsupported weekday: " + day);
        }
    }

    private static double parseTime(String value) {
        String[] parts = value.trim().split("[.:]");
        if (parts.length > 2) {
            throw new IllegalArgumentException("Time must be HH.MM or HH:MM");
        }
        int hour = Integer.parseInt(parts[0]);
        int minute = parts.length == 1 ? 0 : Integer.parseInt(parts[1]);
        if (hour < 0 || hour >= 24 || minute < 0 || minute >= 60) {
            throw new IllegalArgumentException("Time must be between 00:00 and 23:59");
        }
        return hour + minute / 100.0;
    }

    private static int toMinutes(double time) {
        if (!Double.isFinite(time) || time < 0) {
            throw new IllegalArgumentException("Invalid class start time: " + time);
        }
        int hour = (int) time;
        int minute = (int) Math.round((time - hour) * 100);
        if (hour >= 24 || minute >= 60) {
            throw new IllegalArgumentException("Invalid class start time: " + time);
        }
        return hour * 60 + minute;
    }

    private static String[][] emptySchedule() {
        String[][] schedule = new String[DAY_COUNT][HOURS_PER_DAY];
        for (String[] day : schedule) {
            Arrays.fill(day, "Free");
        }
        return schedule;
    }

    private static String[][] copySchedule(String[][] schedule) {
        String[][] copy = new String[schedule.length][];
        for (int day = 0; day < schedule.length; day++) {
            copy[day] = schedule[day].clone();
        }
        return copy;
    }

    private static String scheduleKey(String[][] schedule) {
        StringBuilder key = new StringBuilder();
        for (String[] day : schedule) {
            for (String slot : day) {
                key.append(slot.length()).append(':').append(slot);
            }
        }
        return key.toString();
    }
}
