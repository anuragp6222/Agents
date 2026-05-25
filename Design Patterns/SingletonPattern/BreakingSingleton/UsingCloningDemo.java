package SingletonPattern.BreakingSingleton;

public class UsingCloningDemo {
    public static void main(String[] args) throws Exception {
        Person p1 = Person.getInstance();

        Person p2 = (Person)p1.clone();

        System.out.println(p1 == p2);

        /*
        
        For This Either throw CloneNotSupportedException
        or
        return instance;

        */
        
    }
}
