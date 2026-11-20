public class Subject {
    private String className;
    private boolean iswl;
    private double classLength;
    private int priority;

    private ClassTimes classTimes;
    // // potentially, maybe not for rn
    // private boolean mandatoryAttendance;

    // assuming we have 0 erronous entries
    public Subject(String className, double classLength, int priority, String [] dates, double [] times, boolean wl) {
        if (className == null || className.trim().isEmpty()) {
            throw new IllegalArgumentException("Class name cannot be empty");
        }
        if (!Double.isFinite(classLength) || classLength <= 0) {
            throw new IllegalArgumentException("Class length must be a positive number of hours");
        }
        this.className = className;
        this.classLength = classLength;
        this.priority = priority;
        this.iswl = wl;
        this.classTimes = new ClassTimes(times, dates);
    }

    // getclasstimesusing index for recursion lateer

    public double getTime(int idx) {
        return classTimes.getTime(idx);
    }
    public String getDate(int idx) {
        return classTimes.getDates(idx);
    }
    public int getPriority() {
        return priority;
    }
    public String getName() {
        return this.className;
    }
    public double classLength() {
        return this.classLength;
    }
    public boolean isWl() {
        return this.iswl;
    }

    public int getOptionCount() {
        return classTimes.getOptionCount();
    }
}
