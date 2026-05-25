
package Custom_Exception;

public class UserValidator {
    public void validate(User user){

        if(user == null){
            throw new CustomAgeException("User cannot be null");
        }

        if(user.getAge() < 18){
            throw new CustomAgeException("Age must be over 18 ");

        }

        if (user.getAge()>60) {
            throw new CustomAgeException("Age must me less than 60");
        }

        System.out.println("User is valid: " + user.getName());
        
    }
}
