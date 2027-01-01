---
title:  "유니티에서 사용하는 선택 정렬(SelectSort) 핵심 정리"
excerpt: Unity에서 사용하는 선택 정렬(SelectSort)

categories:
  - Algorithm
tags:
  - [Algorithm, SelectSort, 선택 정렬, 정렬]

toc: true
toc_sticky: true
 
date: 2022-04-30
last_modified_at: 2027-01-02
---

## 개요
선택 정렬(SelectSort)이란?
=> 해당 순서에 값을 넣을 위치는 이미 정해져 있고, 그 위치에 어떤 값을 넣을지 선택하는 알고리즘<br>

삽입정렬과의 차이점
* 선택정렬 : 배열에서 해당 자리를 이미 선택하고 그 자리에 오는 값을 찾는 것
* 삽입정렬 : 배열의 모든 요소를 앞에서부터 차례대로 이미 정렬된 배열 부분과 비교하여 자신의 위치를 찾아 삽입하는 것

정렬하는 과정
1. 배열에서 최소값을 찾는다.
2. 최소값이 배열의 맨 앞의 값보다 작으면 자리를 교체한다.
3. 맨 앞의 값를 제외한 1~2 과정을 반복한다.
<br>

![selectionsort](https://user-images.githubusercontent.com/40765022/189513532-3df318bf-e2d7-48e1-b46b-d9c844f8cfec.png)
> (이미지 출처 :https://programmercave0.github.io/blog/2017/08/29/C++-Selection-sort-using-STL)

<br>

* 장점
  * 거품정렬(Bubble sort)과 마찬가지로 알고리즘이 단순합니다.
  * 정렬을 위한 비교 횟수는 많지만, 거품정렬(Bubble Sort)에 비해 실제로 교환하는 횟수는 적기 때문에 많은 교환이 일어나야 하는 자료상태에서 비교적 효율적이다.
  * 버블정렬(Bubble Sort)와 마찬가지로 정렬하고자 하는 배열 안에서 교환하는 방식(제자리 정렬, In-place Sort)이므로, 추가 배열을 만들지 않고 O(1) 보조 공간을 사용한다. 

*  단점
   * 시간복잡도가 O(n^2)으로, 비효율적이다.
   * 불안정 정렬(Unstable Sort)이다.
 <br>

## 유니티에서 예제
---

### 소스코드
아래 UI 예시는 쉼표로 구분된 유효한 정수 입력을 전제로 합니다. 실제 UI는 TryParse로 잘못된 입력을 처리하세요. 유니티를 기준으로 작성하였으나 기본적으로 C#이기때문에 숫자를 입력하고 출력하는 부분 외에는 바로 참고하셔도 무방합니다.<br><br>

[초기화 및 출력함수]<br>
``` C#
#region private
    [SerializeField] InputField m_input_txt;
    [SerializeField] Text m_answer_txt;

    string[] m_split_text;
    string m_input_text, m_output_text;
    List<int> split_number_list;
#endregion

    private void Awake()
    {
        m_input_text = null;
        m_output_text = null;

        split_number_list = new List<int>();
    }

    /// <summary>
    /// splite number and add in to list
    /// </summary>
    void InitList()
    {
        split_number_list.Clear();
        m_output_text = string.Empty;
        m_input_text = m_input_txt.text;

        // split text of inputfield
        m_split_text = m_input_text.Split(',');

        // add splited text into int list(split_number_list) 
        for (int count = 0; count < m_split_text.Length; count++) {
            split_number_list.Add(int.Parse(m_split_text[count].Trim()));
        }
    }

    /// <summary>
    /// Show number list
    /// </summary>
    void ShowText()
    {
        for (int count = 0; count < split_number_list.Count; count++) {
            m_output_text += split_number_list[count].ToString() + " ";
        }

        // Display result of SelectSort
        m_answer_txt.text = m_output_text;
    }
```
![2022-04-29-HeapSort_000](https://user-images.githubusercontent.com/40765022/166093945-b77e9b75-c2dd-4d33-a4a6-97fb30f0821e.png)
<br><br>

[초기화, 정렬, 출력을 실행] <br>
``` C#
    /// <summary>
    /// activate when press enter
    /// </summary>
    public void OnclickEnter()
    {
        InitList();
        SelectSort();
        ShowText();
    }
```
<br>

[선택정렬]<br>
``` C#
    /// <summary>
    /// Select Sort
    /// </summary>
    /// <param name="root_num">first num</param>
    /// <param name="max_num">last num</param>
    private void SelectSort()
    {
        for(int count = 0; count < split_number_list.Count; count++) {
            int _min = count;
            for(int section = count+1; section < split_number_list.Count; section++) {
                if(split_number_list[_min] > split_number_list[section]) {
                    _min = section;
                }
            }
            Swap(count, _min);
            Debug.Log("Process");
            for(int state = 0; state < split_number_list.Count; state ++) {
                Debug.Log(split_number_list[state] + " , ");
            }
        }
    }

    /// <summary>
    /// Swap number which is in splited list
    /// </summary>
    /// <param name="num_1">first num</param>
    /// <param name="num_2">second num</param>
    private void Swap(int num_1, int num_2)
    {
        int temp = split_number_list[num_1];
        split_number_list[num_1] = split_number_list[num_2];
        split_number_list[num_2] = temp;
    }
```
<br>

[전체 코드]<br>
``` C#
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;
public class SelectSortManager : MonoBehaviour
{
#region private
    [SerializeField] InputField m_input_txt;
    [SerializeField] Text m_answer_txt;

    string[] m_split_text;
    string m_input_text, m_output_text;
    List<int> split_number_list;
#endregion

    private void Awake()
    {
        m_input_text = null;
        m_output_text = null;

        split_number_list = new List<int>();
    }

    /// <summary>
    /// splite number and add in to list
    /// </summary>
    void InitList()
    {
        split_number_list.Clear();
        m_output_text = string.Empty;
        m_input_text = m_input_txt.text;

        // split text of inputfield
        m_split_text = m_input_text.Split(',');

        // add splited text into int list(split_number_list) 
        for (int count = 0; count < m_split_text.Length; count++) {
            split_number_list.Add(int.Parse(m_split_text[count].Trim()));
        }
    }

    /// <summary>
    /// Select Sort
    /// </summary>
    /// <param name="root_num">first num</param>
    /// <param name="max_num">last num</param>
    private void SelectSort()
    {
        for(int count = 0; count < split_number_list.Count; count++) {
            int _min = count;
            for(int section = count+1; section < split_number_list.Count; section++) {
                if(split_number_list[_min] > split_number_list[section]) {
                    _min = section;
                }
            }
            Swap(count, _min);
            Debug.Log("Process");
            for(int state = 0; state < split_number_list.Count; state ++) {
                Debug.Log(split_number_list[state] + " , ");
            }
        }
    }

    /// <summary>
    /// Swap number which is in splited list
    /// </summary>
    /// <param name="num_1">first num</param>
    /// <param name="num_2">second num</param>
    private void Swap(int num_1, int num_2)
    {
        int temp = split_number_list[num_1];
        split_number_list[num_1] = split_number_list[num_2];
        split_number_list[num_2] = temp;
    }

    /// <summary>
    /// Show number list
    /// </summary>
    void ShowText()
    {
        for (int count = 0; count < split_number_list.Count; count++) {
            m_output_text += split_number_list[count].ToString() + " ";
        }

        // Display result of SelectSort
        m_answer_txt.text = m_output_text;
    }

    /// <summary>
    /// activate when press enter
    /// </summary>
    public void OnclickEnter()
    {
        InitList();
        SelectSort();
        ShowText();
    }
}

```
<br>

## 실무 심화: 정렬 결과와 비용을 함께 검증

선택 정렬은 n개 원소에서 비교 횟수가 항상 n(n−1)/2이며 실제 교환은 최대 n−1회다. 이미 정렬되어 있어도 전체 비교는 피하지 못한다. 아래는 Unity UI에 종속되지 않는 정렬 함수다.

![선택 정렬 실무: 비교와 교환 횟수](/assets/images/editorial/algorithm-selectsort-deep-dive.svg)

*미정렬 suffix → 최솟값 찾기 → 한 번 swap*

~~~csharp
using System;
public static class SelectionSorter {
    public static int Sort(int[] a) {
        int swaps=0;
        for(int i=0;i<a.Length-1;i++) {
            int min=i;
            for(int j=i+1;j<a.Length;j++)
                if(a[j]<a[min]) min=j;
            if(min!=i) {
                int temp=a[i];a[i]=a[min];a[min]=temp;
                swaps++;
            }
        }
        return swaps;
    }
}
~~~

예제 [3,1,2]는 3회 비교, 2회 교환 후 [1,2,3]이다. [(2,A),(2,B),(1,C)]를 한 번 교환하면 [(1,C),(2,B),(2,A)]가 되어 동점의 순서가 바뀐다. 안정성이 필요하면 안정 정렬을 사용한다. 기존 Unity 코드는 반복 클릭 시 배열과 출력 문자열을 초기화해야 한다. 실전 대량 정렬은 Array.Sort 등 검증된 구현을 사용하고, 선택 정렬은 교환 비용이 크고 데이터 수가 작을 때 비교한다.


[Top](#){: .btn .btn--primary }{: .align-right}
