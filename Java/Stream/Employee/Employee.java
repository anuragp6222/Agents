package Stream.Employee;

import java.time.LocalDate;

public class Employee {
    private int employeeId;
    private String name;
    private int age;
    private String gender;
    private String department;
    private double salary;
    private LocalDate joiningDate;

    public Employee(int employeeId, String name, int age, String gender,
                    String department, double salary, LocalDate joiningDate) {
        this.employeeId = employeeId;
        this.name = name;
        this.age = age;
        this.gender = gender;
        this.department = department;
        this.salary = salary;
        this.joiningDate = joiningDate;
    }

    public int getEmployeeId() { return employeeId; }
    public String getName() { return name; }
    public int getAge() { return age; }
    public String getGender() { return gender; }
    public String getDepartment() { return department; }
    public double getSalary() { return salary; }
    public LocalDate getJoiningDate() { return joiningDate; }

    @Override
    public String toString() {
        return name + " (" + department + ")";
    }
}
