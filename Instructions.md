1. Trainer Role 
    -> Allow trainer to add questions to Course
    -> Allocate course to Trainees
    -> View course score for each trainee 

2. Trainee
    -> Allow to view allocated course evaluation
    -> Start course evaluation based on questions defined.
    -> Once clicks on submit, the answers should be sent along with the questions to LLM and evaluated and scored
    -> Update the score in DB for the user and show it on screen

3. Admin
    -> Add user and assign role like trainer or trainee or Team Admin 
    -> Team Admin who can assign trainer or trainee within his team 


- Pre Req commands to run
Start LLM - CodeGemma
    ollama run codegemma:2b

Start the application
    streamlit run trainee-shell-evaluation.py 
    Access it on - http://localhost:8501
    
    open-webui serve
Access it on - http://localhost:8080/

Added additional swap space using below commands:

sudo fallocate -l 8G /extra_swapfile  # create an 8 GB file
sudo chmod 600 /extra_swapfile  # make sure the file is only accessible by the root user
sudo mkswap /extra_swapfile  # initialize the swap file
sudo swapon /extra_swapfile  # activate and start using the swap file

Pending
========

Trainer View
- Split the different sections to multiple pages as a menu in left hand side (LHS)
    - Create Course
    - Add questions to course evaluation
    - Upload training material
    - View Questions in Course
    - Assign Course to Trainee
    - View Trainee Results. Put it in tabular format with search/filter option for trainee name, course name, date picker - from and to date
    table should have 
     sl.no  | Trainee Name  | Course Name   | Final Score   | View Detailed Answers
    - Give option to download the results


Trainee View
    - Add button "Run" to execute the code user has put in answer textbox and it should run inside the docker container and output the result. If it's successful, then allow to click on submit
    - Clear out the answer textbox when going to the next question
    - add feature for storing the total time taken to complete each question and the whole evaluation. Also, set timer while assigning questions in trainer view and ensure the test gets logged out after this time.

Admin View
    -> Team Admin who can assign trainer or trainee within his team 
