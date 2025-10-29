let btn = document.getElementsByTagName('button')[0];

btn.addEventListener('click', function () {
    let email = document.getElementById('email');
    let password = document.getElementById('password');
    let role = document.getElementById('role');

    console.log(email);
    console.log(password);
    console.log(role);

    document.body.style.backgroundColor = 'orange';
})