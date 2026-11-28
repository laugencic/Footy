document.addEventListener('DOMContentLoaded',function(){
    let submit=document.getElementById('submit')
    let next=document.getElementById('next')

    submit.addEventListener('click',async function player_checker(event) {
        let answer=document.getElementById('answer').value

        event.preventDefault()
        try{
            const response=await fetch('players',{
                method:'POST',
                headers:{
                    'Content-Type':'application/json',
                    'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value
                },
                body:JSON.stringify({
                    answer,
                    action:'submit'
                })
            })
            const data=await response.json()

            console.log(data)
        }
        catch(error){
            console.log(error)
        }


    })



    next.addEventListener('click',(event)=>{
        event.preventDefault()
        window.alert('you clicked next')
    })
})