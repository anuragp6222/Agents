package Annotations;

import java.lang.reflect.Method;

public class App {
    @CustomAnnotations(value = "Anurag")
    public void myMeth(){
        
    }

    public static void main(String[] args) throws Exception {
        Class<?> clazz = App.class;

        //Getting that Method
        Method method = clazz.getDeclaredMethod("myMeth");
        
        //Check if annotation is present
        if(method.isAnnotationPresent(CustomAnnotations.class)){
            CustomAnnotations annotations = method.getAnnotation(CustomAnnotations.class);

            System.out.println("Value: " + annotations.value());
        }

        App ap = new App();
        ap.voteMe(25);
    }

    @InvalidAge(minAge = 18) // this set the annotations min value
    public void voteMe(int age) throws Exception{

        Class<?> clazz2 = this.getClass(); // When creating object of same class
        InvalidAge i =clazz2.getMethod("voteMe", int.class).getAnnotation(InvalidAge.class);
        if (age < i.minAge()) {
            System.out.println("Not Eligible");
        } else{
            System.out.println("Eligible");
        }

    }
}
