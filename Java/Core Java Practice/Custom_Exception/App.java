package Custom_Exception;

public class App {

    public static void main(String[] args) {
        UserValidator validator = new UserValidator();

    try{
        User user1 = new User("Anurag", 18);
        validator.validate(user1);
    }
    catch(CustomAgeException e){
        System.out.println("Validation Failed: " + e.getMessage());

    }

    }
}
