package Optional;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

public class OptionalDemo {
    public static void main(String[] args) {
        //Person p = null;
        //We are trying to perform operation which doesn't exist
        //System.out.println(p.getName());


        List<String> al = new ArrayList<>();
        al.add("Anurag");
        al.add("Shyam");
        al.add("Ram");
        al.add(null);

        for(String st : al){
          //  System.out.println(st.toUpperCase()); // -> CAuse Error since we are performing operation(Null Pointer Exception)
            System.out.println(st); // No Issue -> Since we are not performing Operation
        }

        //By Using Optional

        for(String st: al){
            Optional<String> c = Optional.ofNullable(st);
            // if (c.isPresent()) {
            //     System.out.println(c.get().toUpperCase());
            // }else{
            //     System.out.println("Not Found");
            // }

            System.out.println(c.orElse("Data Not Found"));

            /*
                    >>>OR<<<
            println(c.orElse("Data Not Found"));
            println(c.orElseThrow("Not Found"));
            */

        }
    }
}
