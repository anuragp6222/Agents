package Reflection;
import java.lang.reflect.Field;
import java.lang.reflect.Method;

public class ReflectionDemo {
 
    

    public static void main(String[] args) throws Exception {
        Class<?> class1 = Class.forName("Person");
        // Object o = class1.newInstance();
        //Since Constructor is also private 
        var  declaredConstructor = class1.getDeclaredConstructor(String.class);
        declaredConstructor.setAccessible(true);

        
       Object obj = declaredConstructor.newInstance("Anurag"); // since the Person class has permetarized constructor
       Field field= class1.getDeclaredField("name");
       field.setAccessible(true);
       System.out.println("The private Field Value is: " + field.get(obj));

       //For accessing private Methods
       Method m = class1.getDeclaredMethod("sayHello");
       m.setAccessible(true);
       m.invoke(obj);


       // Incase we have multiple private Field
       Class<?> class2 = Class.forName("Employee");
       Object obj2 = class2.newInstance();

       Field[] fields = class2.getDeclaredFields();
       for(Field f : fields){
        f.setAccessible(true);
        System.out.println(f.getName() + " " + f.get(obj2));
       }

       

        
    }
    
}

class Person {

    private String name;

    private Person(String name){
        this.name = name;
    }

    private void sayHello() {
        System.out.println("Hello, my name is: " + name);
    }
}

class Employee{

    private int age = 23;
    private String name = "Anurag";
    public int getAge() {
        return age;
    }
    public void setAge(int age) {
        this.age = age;
    }
    public String getName() {
        return name;
    }
    public void setName(String name) {
        this.name = name;
    }

    
}
