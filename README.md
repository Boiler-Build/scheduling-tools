# scheduling-tools

Run `javac *.java` followed by `java Main` to enter classes and their time options.
For each time option, enter its meeting days and start time. Day patterns such as
`MWF` schedule a class on Monday, Wednesday, and Friday at that time; `T` is
Tuesday and `R` is Thursday. Enter separate time options when a class has
alternative meeting times (for example, 9:00 or 11:00). Times accept `HH.MM` or
`HH:MM`; class lengths are entered in hours. Classes are considered in priority
order (1 is highest), and West Lafayette classes reserve two hours before and
after for shuttle travel.

The scheduler generates each distinct valid schedule for the accepted classes.
It writes a text snapshot for each one under `scheduleSnapshots/` and keeps the
corresponding `Schedule` objects in `Main.getScheduleSnapshots()` for the current
process. Each snapshot displays Monday through Friday as columns and hourly time
slots as rows.