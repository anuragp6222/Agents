package Iterator;

import java.util.ArrayList;
import java.util.Enumeration;
import java.util.Iterator;
import java.util.List;
import java.util.ListIterator;
import java.util.Vector;

public class IteratorDemo {
    
     public static void main(String[] args) {
        System.out.println("Using Enumeration");
        //Only implemented on legacy Collection
        Vector v = new Vector();
        v.add("Anurag");
        v.add("Ram");
        v.add("Shyam");
        
        Enumeration<String> e = v.elements();
        while(e.hasMoreElements()){
            System.out.println(e.nextElement());
        }
        System.out.println("Using Iterator");
        //Universal Implemented on every type of collection
        Iterator<String> it = v.iterator();
        while(it.hasNext()){
            System.out.println(it.next());
        }
        
        System.out.println("Using ListIterator");
        //Only Implemented on list not Universal
        List<String> li = new ArrayList<>();
        li.add("Anurag ");
        li.add("Ram");
        li.add("Shyam");
        
        ListIterator<String> litr = li.listIterator();
        System.out.println(">>>Top Down<<<");
        while(litr.hasNext()){
            System.out.println(litr.next());
        }
        System.out.println(">>>Botton UP<<<");
        while(litr.hasPrevious()){
            System.out.println(litr.previous());
        }
        
        
    }
}
