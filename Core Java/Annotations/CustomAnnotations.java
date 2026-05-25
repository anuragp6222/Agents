package Annotations;

import java.lang.annotation.ElementType;
import java.lang.annotation.Inherited;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface CustomAnnotations {
    String value();

    //it internally Create a value method and that method return some value;
    /*
    public interface CustomAnnotation extends Annotation{
    public String value = " ";

    public String value() {
    return value;
    }
    
    }
    */

}


