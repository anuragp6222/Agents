package Stream.Student;

public class Student {

    int id;
    String name;
    int age;
    String gender;
    String stream;
    int PassingYear;
    double grade;

    public Student(int id, String name, int age, String gender, String stream, int passingYear, double grade) {
        this.id = id;
        this.name = name;
        this.age = age;
        this.gender = gender;
        this.stream = stream;
        PassingYear = passingYear;
        this.grade = grade;
    }

    public int getId() {
        return id;
    }

    public void setId(int id) {
        this.id = id;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public int getAge() {
        return age;
    }

    public void setAge(int age) {
        this.age = age;
    }

    public String getGender() {
        return gender;
    }

    public void setGender(String gender) {
        this.gender = gender;
    }

    public String getStream() {
        return stream;
    }

    public void setStream(String stream) {
        this.stream = stream;
    }

    public int getPassingYear() {
        return PassingYear;
    }

    public void setPassingYear(int passingYear) {
        PassingYear = passingYear;
    }

    public double getGrade() {
        return grade;
    }

    public void setGrade(double grade) {
        this.grade = grade;
    }

    @Override
    public String toString() {
        return "Student [id=" + id + ", name=" + name + ", age=" + age + ", gender=" + gender + ", stream=" + stream
                + ", PassingYear=" + PassingYear + ", grade=" + grade + "]";
    }

    

    

}
