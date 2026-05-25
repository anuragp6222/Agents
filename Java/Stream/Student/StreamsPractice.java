package Stream.Student;
import java.security.KeyStore.Entry;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.DoubleSummaryStatistics;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;
import java.util.function.Function;
import java.util.stream.Collector;
import java.util.stream.Collectors;

public class StreamsPractice {
    public static void main(String[] args) {
        List<Student> studentList = new ArrayList<>();
            studentList.add(new Student(1, "Alice", 20, "Female", "Computer Science", 2020, 88.5));
            studentList.add(new Student(2, "Bob", 22, "Male", "Mechanical", 2019, 72.0));
            studentList.add(new Student(3, "Charlie", 21, "Male", "Electrical", 2021, 65.3));
            studentList.add(new Student(4, "Diana", 23, "Female", "Computer Science", 2018, 91.2));
            studentList.add(new Student(5, "Eva", 19, "Female", "Civil", 2022, 76.4));
            studentList.add(new Student(6, "Frank", 24, "Male", "Mechanical", 2017, 82.0));
            studentList.add(new Student(7, "George", 20, "Male", "Computer Science", 2020, 89.7));
            studentList.add(new Student(8, "Hannah", 21, "Female", "Electrical", 2021, 68.0));
            studentList.add(new Student(9, "Irene", 22, "Female", "Civil", 2019, 80.2));
            studentList.add(new Student(10, "Jack", 23, "Male", "Computer Science", 2018, 85.5));
            studentList.add(new Student(11, "Karen", 20, "Female", "Mechanical", 2020, 75.3));
            studentList.add(new Student(12, "Leo", 24, "Male", "Electrical", 2017, 83.0));
            studentList.add(new Student(13, "Mona", 21, "Female", "Civil", 2021, 67.8));
            studentList.add(new Student(14, "Nathan", 23, "Male", "Computer Science", 2018, 92.4));
            studentList.add(new Student(15, "Olivia", 19, "Female", "Mechanical", 2022, 78.6));
            studentList.add(new Student(16, "Paul", 22, "Male", "Civil", 2019, 69.5));
            studentList.add(new Student(17, "Quincy", 20, "Male", "Electrical", 2020, 74.1));
            studentList.add(new Student(18, "Rachel", 21, "Female", "Computer Science", 2021, 88.9));
            studentList.add(new Student(19, "Steve", 24, "Male", "Mechanical", 2016, 81.0));
            studentList.add(new Student(20, "Tina", 23, "Female", "Civil", 2018, 86.5));
            studentList.add(new Student(21, "Uma", 22, "Female", "Electrical", 2019, 79.4));
            studentList.add(new Student(22, "Victor", 21, "Male", "Computer Science", 2020, 90.2));
            studentList.add(new Student(23, "Wendy", 20, "Female", "Mechanical", 2021, 73.5));
            studentList.add(new Student(24, "Xander", 23, "Male", "Civil", 2017, 68.7));
            studentList.add(new Student(25, "Yara", 19, "Female", "Electrical", 2022, 82.6));

            // Duplicate Names & IDs
            studentList.add(new Student(26, "Alice", 22, "Female", "Mechanical", 2019, 88.5)); // Same name as ID=1
            studentList.add(new Student(27, "Bob", 22, "Male", "Mechanical", 2019, 72.0));     // Duplicate of ID=2
            studentList.add(new Student(28, "Zane", 0, "Male", "Unknown", 2020, 0.0));         // Edge case: age 0, unknown dept, 0 marks
            studentList.add(new Student(29, "Mona", 21, "Female", "Civil", 2021, 67.8));       // Duplicate of ID=13
            studentList.add(new Student(30, "Eva", 19, "Female", "Civil", 2022, 76.4));        // Duplicate of ID=5


            //Question 1 : Counting Male and female Student 
            Map<String, Long> collect = studentList.stream().collect(Collectors.groupingBy(Student::getGender,Collectors.counting()));


            System.out.println(collect);

            System.out.println();
            //Question 2 :  Print name of all Stream

            List<String> collect2 = studentList.stream().map(Student::getStream).distinct().toList();
            System.out.println(collect2);


            System.out.println();
            //Quetion 3 : Average Age of Male and Female Student 

            Map<String,Double> collect3 = studentList.stream().collect(Collectors.groupingBy(Student::getGender, Collectors.averagingInt(Student::getAge)));
            System.out.println(collect3);

            System.out.println();
            //Question 4 : Detail of Student with highest percentage

            Optional<Student> max = studentList.stream().max(Comparator.comparingDouble(Student::getGrade));
            max.ifPresent(System.out::println);


            System.out.println();
            //Question 5 : Name of student enrolled after 2018
            List<String> collect4 = studentList.stream().filter(e -> e.getPassingYear() > 2018).map(Student::getName).toList();
            System.out.println(collect4);

            System.out.println();
            //Question 6 : Student in each stream
            Map<String, Long> collect5 = studentList.stream().collect(Collectors.groupingBy(Student::getStream,Collectors.counting()));
            System.out.println(collect5);

            System.out.println();
            //Question 7 : Average Percentage in Each Stream
            Map<String, Double> collect6 = studentList.stream().collect(Collectors.groupingBy(Student::getStream,Collectors.averagingDouble(Student::getGrade)));
            System.out.println(collect6);

            System.out.println();
            //Question 8 : Detail of youngest Male in CSE Stream
            Optional<Student> min = studentList.stream().filter(e -> e.getGender().equalsIgnoreCase("Male")).filter(s -> s.getStream().equalsIgnoreCase("Computer Science")).min(Comparator.comparingInt(Student::getAge));
            min.ifPresent(System.out::println);

            System.out.println();
            //Question 9 : Student with earliest year of enrollment
            Optional<Student> min2 = studentList.stream().min(Comparator.comparingInt(Student::getPassingYear));
            min2.ifPresent(System.out::println);



            System.out.println();
            //Question 10 : count male and female student in electrical engineering dept
            Map<String, Long> collect7 = studentList.stream().filter(e -> e.getStream().equalsIgnoreCase("Electrical")).collect(Collectors.groupingBy(Student::getGender, Collectors.counting()));
            System.out.println(collect7);

            System.out.println();
            //Question 11 : Average percentage of male and female
            Map<String, Double> collect8 = studentList.stream().collect(Collectors.groupingBy(Student::getGender, Collectors.averagingDouble(Student::getGrade)));
            System.out.println(collect8);

            System.out.println();
            //Question 12 : List the name of student in each Dept
            Map<String, List<Student>> collect9 = studentList.stream().collect(Collectors.groupingBy(Student::getStream));
            collect9.forEach((stream , stuList)->{
                System.out.println("Dept: " + stream);
                stuList.forEach(System.out::println);
            });

            System.out.println();
            //Question 13: total and average percentage of each organization

            Map<String, DoubleSummaryStatistics> collect10 = studentList.stream().collect(Collectors.groupingBy(Student::getStream, Collectors.summarizingDouble(Student::getGrade)));
            collect10.forEach((dept, stats) -> {
                System.out.println("Department : " + dept);
                System.out.println("Total percentage " + stats.getSum());
                System.out.println("Average Percantage " + stats.getAverage());
            });

            System.out.println();
            //Question 14: *Separate students who are <=25 years and >25 years into two groups.
            Map<Boolean, List<Student>> collect11 = studentList.stream().collect(Collectors.partitioningBy(s->s.getAge() > 25));
            System.out.println(collect11);

            System.out.println();
            //Question 15:Find the oldest student: age, name, and department.

            Optional<Student> min3 = studentList.stream().min(Comparator.comparingInt(Student::getPassingYear));
            min3.ifPresent(s -> {
                System.out.println(s.getName());
                System.out.println(s.getAge());
                System.out.println(s.getStream());
            });

            System.out.println();
            //Question 16:Find duplicate student names.

            Set<String> collect12 = studentList.stream().collect(Collectors.groupingBy(Student::getName, Collectors.counting())).entrySet().stream().filter( s -> s.getValue() > 1).map(Map.Entry::getKey).collect(Collectors.toSet());
            System.out.println(collect12);

            
            //Question 17:Sort students by percentage in descending order.
            System.out.println();
            List<Student> list = studentList.stream().sorted(Comparator.comparingDouble(Student::getGrade).reversed()).toList();
            System.out.println(list);

            System.out.println();
            //Question 18: 18.	Find names of students with the same percentage (duplicate scores).
            List<String> collect13 = studentList.stream().collect(Collectors.groupingBy(Student::getGrade)).values().stream().filter(list1 -> list1.size() >1).flatMap(List::stream).map(Student::getName).collect(Collectors.toList());
            System.out.println(collect13);

            System.out.println();
            //Question 19:Find student(s) with the second highest percentage
            List<Double> list2 = studentList.stream().map(Student::getGrade).distinct().sorted(Comparator.reverseOrder()).skip(1).limit(1).toList();
            //Or
            String string = studentList.stream().map(Student::getGrade).distinct().sorted(Comparator.reverseOrder()).skip(1).findFirst().toString();
            //Or
            List<Student> list3 = studentList.stream().map(Student::getGrade).distinct().sorted(Comparator.reverseOrder()).skip(1).limit(1).flatMap(secHigh -> 
                studentList.stream().filter(s -> s.getGrade() == secHigh)
            ).toList();
            System.out.println(list2);
            System.out.println(string);
            System.out.println(list3);

            System.out.println();
            //Question 20:Group students by age.
             Map<Integer, List<String>> collect14 = studentList.stream().collect(Collectors.groupingBy(Student::getAge,Collectors.mapping(Student::getName, Collectors.toList())));

             System.out.println(collect14);
             System.out.println();
             //This will print whole student object
            Map<Integer, List<Student>> collect15 = studentList.stream().collect(Collectors.groupingBy(Student::getAge));
            System.out.println(collect15);


            System.out.println();
            //Question 21:Filter students whose names start with 'A'.
            List<String> collect16 = studentList.stream().map(Student::getName).filter(s -> s.trim().toLowerCase().startsWith("a")).collect(Collectors.toList());
            System.out.println(collect16);
            System.out.println();
            //Or
            List<Student> list4 = studentList.stream().filter(s -> s.getName().toLowerCase().startsWith("a")).toList();
            //Or
            studentList.stream().filter(s -> s.getName().startsWith("A")).map(Student::getName).toList();
            System.out.println(list4);

            System.out.println();
            //Question 22.Count students with palindrome names (e.g., Ada, Bob).
            Long collect17 = studentList.stream().map(Student::getName).filter(Objects::nonNull).filter(name -> {
                String s = name.trim().toLowerCase();
                return s.equals(new StringBuilder(s).reverse().toString());
            })
            .collect(Collectors.counting());//.count()
            System.out.println(collect17);
            //DO by yourself using Helper functions

            System.out.println();
            //Question 23.	Print comma-separated names of all students.
            String collect18 = studentList.stream().map(Student::getName).filter(Objects::nonNull).collect(Collectors.joining(", "));
            System.out.println(collect18);
            System.out.println();

            //Automatically add , because of to String
            List<StringBuilder> list5 = studentList.stream().map(Student::getName).map(name -> {
                String s =  name.trim();
                return new StringBuilder().append(s + " ");
            }).toList();
            System.out.println(list5);

            System.out.println();
            //Question 24.	Check if any student has a percentage above 95%.

            boolean present = studentList.stream().filter(s -> s.getGrade() > 95).findAny().isPresent();
            System.out.println(present);
            //Or
            System.out.println();
            boolean anyMatch = studentList.stream().anyMatch(s -> s.getGrade() > 95);
            System.out.println(anyMatch);

            System.out.println();

            //Or When find Name of Student having score greater than 95
            List<String> list6 = studentList.stream().filter(s -> s.getGrade() >= 95.00).map(Student::getName).toList();
            System.out.println(list6);



            


    }
}
