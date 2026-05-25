package SingletonPattern.BreakingSingleton;

import java.lang.reflect.Constructor;

public class UsingReflectionDemo {
    public static void main(String[] args) throws Exception {
        Person p1 = Person.getInstance();

       Constructor<Person> constructor =  Person.class.getDeclaredConstructor();
       constructor.setAccessible(true);

       Person p2 = constructor.newInstance();

       System.out.println(p1 == p2);

       /* 

       To Prevent It inside Person Class Use

        1: 
        private Person() {
            if (instance != null) {
                throw new RuntimeException("Use getInstance()");
            }
        }
        2:
        Use Enum


        enum Person{
        INSTANCE;
        }

        Person p1 = Person.INSTANCE;
        Person p2 = Person.INSTANCE;
       
       */
    }
}
